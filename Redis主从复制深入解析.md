# Redis主从复制深入解析

> 针对面试中暴露的Redis主从复制锁问题的深入解析

## 📋 目录

1. [主从复制基础](#主从复制基础)
2. [复制流程详解](#复制流程详解)
3. [主从切换时的锁丢失问题](#主从切换时的锁丢失问题)
4. [解决方案](#解决方案)
5. [实践代码](#实践代码)

---

## 主从复制基础

### 什么是主从复制？

Redis主从复制是指将一个Redis服务器（Master）的数据复制到多个Redis服务器（Slave）的过程。主服务器负责写操作，从服务器负责读操作，实现读写分离。

### 主从复制的优势

- **数据冗余**：多份数据副本，提高数据安全性
- **读写分离**：主节点写，从节点读，提升性能
- **故障恢复**：主节点故障时，从节点可以升级为主节点
- **负载均衡**：多个从节点分担读请求

---

## 复制流程详解

### 1. 全量复制（SYNC）

当从节点首次连接主节点或主从断开时间过长时，会触发全量复制。

**流程：**
1. 从节点向主节点发送 `PSYNC ? -1` 命令
2. 主节点执行 `BGSAVE` 生成RDB文件
3. 主节点将RDB文件发送给从节点
4. 从节点接收RDB文件并加载数据
5. 主节点将复制缓冲区中的写命令发送给从节点
6. 从节点执行这些命令，完成同步

**问题：**
- RDB文件生成和传输耗时，可能阻塞主节点
- 网络带宽消耗大

### 2. 增量复制（PSYNC）

当主从断开时间较短时，可以使用增量复制。

**流程：**
1. 从节点向主节点发送 `PSYNC <runid> <offset>` 命令
2. 主节点检查复制积压缓冲区（replication backlog）
3. 如果offset在缓冲区范围内，发送增量数据
4. 从节点接收并执行命令

**关键组件：**
- **复制积压缓冲区**：主节点维护的固定大小环形缓冲区，保存最近的写命令
- **复制偏移量（offset）**：主从节点各自维护，表示已复制的字节数

---

## 主从切换时的锁丢失问题

### 问题场景（面试重点）

**场景描述：**
1. 客户端A在Master上成功获取分布式锁（SET key value NX EX 30）
2. Master将锁信息写入内存，但**还未同步到Slave**
3. Master突然故障（宕机、网络分区等）
4. Sentinel检测到Master故障，将Slave提升为新的Master
5. 客户端A持有的锁在新Master上**不存在**（因为未同步）
6. 客户端B在新Master上也能获取同一个锁
7. **结果：两个客户端同时持有锁，导致数据不一致**

### 问题根源

**Redis主从复制是异步的！**

- Master执行写命令后立即返回，不等待Slave确认
- 如果Master在同步完成前故障，数据会丢失
- 分布式锁依赖单点Redis，无法保证强一致性

### 时序图

```
时间线：
T1: Client A -> Master: SET lock_key "A" NX EX 30  [成功]
T2: Master -> Client A: OK
T3: Master -> Slave: 开始同步（异步，未完成）
T4: Master 故障！
T5: Sentinel -> Slave: 提升为Master
T6: Client B -> New Master: SET lock_key "B" NX EX 30  [成功！]
T7: Client A 和 Client B 同时持有锁 ❌
```

---

## 解决方案

### 方案1：Redlock算法（Redis官方推荐）

Redlock是Redis作者提出的分布式锁算法，通过多个独立的Redis实例来保证锁的可靠性。

#### 算法流程

1. **获取锁**：
   - 客户端向N个Redis实例（通常5个）发送SET命令
   - 使用相同的key、value和过期时间
   - 记录获取锁的时间

2. **判断成功**：
   - 如果客户端在**大多数实例**（至少N/2+1个）上成功获取锁
   - 且总耗时小于锁的过期时间
   - 则认为获取锁成功

3. **释放锁**：
   - 向所有实例发送DEL命令释放锁

#### 代码示例

```python
import time
import uuid
from redis import Redis

class Redlock:
    def __init__(self, redis_instances, retry_count=3, retry_delay=0.2):
        """
        redis_instances: Redis实例列表
        retry_count: 重试次数
        retry_delay: 重试延迟（秒）
        """
        self.redis_instances = redis_instances
        self.retry_count = retry_count
        self.retry_delay = retry_delay
        self.quorum = len(redis_instances) // 2 + 1  # 大多数
        
    def lock(self, resource, ttl=10000):
        """
        获取锁
        resource: 锁的资源名
        ttl: 锁的过期时间（毫秒）
        """
        identifier = str(uuid.uuid4())
        end_time = time.time() * 1000 + ttl
        
        for attempt in range(self.retry_count):
            n = 0  # 成功获取锁的实例数
            start_time = time.time() * 1000
            
            # 向所有实例尝试获取锁
            for redis_instance in self.redis_instances:
                try:
                    # 使用SET NX PX命令
                    if redis_instance.set(
                        resource, 
                        identifier, 
                        nx=True, 
                        px=ttl
                    ):
                        n += 1
                except Exception as e:
                    print(f"获取锁失败: {e}")
            
            # 计算获取锁的耗时
            elapsed = time.time() * 1000 - start_time
            validity_time = ttl - elapsed - (ttl * 0.01)  # 减去时钟漂移
            
            # 判断是否成功
            if n >= self.quorum and validity_time > 0:
                return {
                    'validity': validity_time,
                    'resource': resource,
                    'identifier': identifier
                }
            
            # 清理已获取的锁
            for redis_instance in self.redis_instances:
                try:
                    redis_instance.delete(resource)
                except:
                    pass
            
            # 等待后重试
            time.sleep(self.retry_delay)
        
        return None
    
    def unlock(self, lock_object):
        """
        释放锁
        """
        resource = lock_object['resource']
        identifier = lock_object['identifier']
        
        # 使用Lua脚本保证原子性
        unlock_script = """
        if redis.call("get", KEYS[1]) == ARGV[1] then
            return redis.call("del", KEYS[1])
        else
            return 0
        end
        """
        
        for redis_instance in self.redis_instances:
            try:
                redis_instance.eval(unlock_script, 1, resource, identifier)
            except Exception as e:
                print(f"释放锁失败: {e}")

# 使用示例
if __name__ == "__main__":
    # 创建多个Redis实例（实际应该是不同的Redis服务器）
    redis1 = Redis(host='localhost', port=6379, db=0)
    redis2 = Redis(host='localhost', port=6380, db=0)
    redis3 = Redis(host='localhost', port=6381, db=0)
    redis4 = Redis(host='localhost', port=6382, db=0)
    redis5 = Redis(host='localhost', port=6383, db=0)
    
    redlock = Redlock([redis1, redis2, redis3, redis4, redis5])
    
    # 获取锁
    lock = redlock.lock("my_resource", ttl=10000)
    if lock:
        print(f"获取锁成功: {lock['identifier']}")
        try:
            # 执行业务逻辑
            print("执行业务逻辑...")
            time.sleep(2)
        finally:
            # 释放锁
            redlock.unlock(lock)
            print("释放锁")
    else:
        print("获取锁失败")
```

#### Redlock的争议

**Martin Kleppmann的质疑：**
1. **时钟问题**：如果系统时钟发生跳跃，可能导致锁提前过期
2. **GC暂停**：JVM GC可能导致客户端暂停，锁过期但客户端不知道
3. **网络延迟**：网络分区可能导致锁状态不一致

**改进建议：**
- 使用fencing token（防护令牌）
- 结合其他分布式协调系统（如ZooKeeper、etcd）

### 方案2：使用Redisson（Java）

Redisson是Redis的Java客户端，提供了完善的分布式锁实现。

```java
// Redisson示例（Java）
RLock lock = redisson.getLock("myLock");
try {
    // 尝试加锁，最多等待100秒，上锁以后10秒自动解锁
    boolean res = lock.tryLock(100, 10, TimeUnit.SECONDS);
    if (res) {
        // 执行业务逻辑
    }
} catch (InterruptedException e) {
    e.printStackTrace();
} finally {
    lock.unlock();
}
```

### 方案3：使用ZooKeeper或etcd

对于强一致性要求的场景，可以使用ZooKeeper或etcd实现分布式锁。

**ZooKeeper分布式锁特点：**
- 强一致性保证
- 基于临时顺序节点
- 支持锁的续期（Session机制）

---

## 实践代码

### 模拟主从切换锁丢失场景

```python
"""
模拟Redis主从切换时的锁丢失问题
"""
import time
import threading
from redis import Redis

class LockLossSimulation:
    def __init__(self):
        # 模拟Master和Slave
        self.master = Redis(host='localhost', port=6379, db=0)
        self.slave = Redis(host='localhost', port=6380, db=0)
        self.lock_key = "distributed_lock"
        self.lock_value = None
        
    def client_a_get_lock(self):
        """客户端A在Master上获取锁"""
        print("[Client A] 尝试在Master上获取锁...")
        result = self.master.set(
            self.lock_key, 
            "client_a", 
            nx=True, 
            ex=30
        )
        if result:
            self.lock_value = "client_a"
            print("[Client A] ✅ 在Master上成功获取锁")
            return True
        else:
            print("[Client A] ❌ 获取锁失败")
            return False
    
    def simulate_master_failure(self):
        """模拟Master故障"""
        print("\n[System] ⚠️  Master发生故障！")
        # 在实际场景中，这里Master会宕机
        # 我们模拟：Master上的锁数据丢失
    
    def slave_promote_to_master(self):
        """Slave提升为Master"""
        print("[System] 🔄 Slave提升为新的Master")
        # 在实际场景中，Sentinel会执行这个操作
        # 新Master上没有之前Master的锁数据
    
    def client_b_get_lock(self):
        """客户端B在新Master上获取锁"""
        print("[Client B] 尝试在新Master上获取锁...")
        # 注意：这里使用slave（现在是新master）
        result = self.slave.set(
            self.lock_key, 
            "client_b", 
            nx=True, 
            ex=30
        )
        if result:
            print("[Client B] ✅ 在新Master上成功获取锁")
            print("\n❌ 问题：Client A 和 Client B 同时持有锁！")
            return True
        else:
            print("[Client B] ❌ 获取锁失败（锁已被占用）")
            return False
    
    def run_simulation(self):
        """运行模拟"""
        print("=" * 50)
        print("模拟Redis主从切换时的锁丢失问题")
        print("=" * 50)
        
        # 步骤1：Client A在Master上获取锁
        if not self.client_a_get_lock():
            return
        
        time.sleep(1)
        
        # 步骤2：模拟Master故障（锁未同步到Slave）
        self.simulate_master_failure()
        time.sleep(1)
        
        # 步骤3：Slave提升为Master
        self.slave_promote_to_master()
        time.sleep(1)
        
        # 步骤4：Client B在新Master上也能获取锁
        self.client_b_get_lock()
        
        print("\n" + "=" * 50)
        print("问题总结：")
        print("1. Redis主从复制是异步的")
        print("2. Master故障时，未同步的数据会丢失")
        print("3. 单点Redis无法保证分布式锁的强一致性")
        print("4. 需要使用Redlock或ZooKeeper等方案")
        print("=" * 50)

if __name__ == "__main__":
    simulation = LockLossSimulation()
    simulation.run_simulation()
```

---

## 总结

### 关键要点

1. **Redis主从复制是异步的**，无法保证强一致性
2. **单点Redis的分布式锁**在主从切换时会丢失
3. **Redlock算法**通过多个独立实例提高可靠性，但仍非完美
4. **强一致性场景**应使用ZooKeeper或etcd

### 面试回答建议

当面试官问到"Redis主从复制锁问题"时，可以这样回答：

> "Redis主从复制是异步的，当Master执行写操作后立即返回，不等待Slave确认。如果Master在数据同步完成前故障，Slave提升为Master后，之前Master上的锁数据可能丢失，导致多个客户端同时持有锁。
> 
> 解决方案有几种：
> 1. 使用Redlock算法，通过多个独立的Redis实例来保证锁的可靠性
> 2. 使用Redisson等成熟的分布式锁库
> 3. 对于强一致性要求高的场景，使用ZooKeeper或etcd实现分布式锁
> 
> 需要注意的是，Redlock算法也存在争议，Martin Kleppmann指出时钟问题和GC暂停可能导致问题，建议结合fencing token使用。"

---

**参考资源：**
- [Redis官方文档 - 复制](https://redis.io/docs/management/replication/)
- [Redis分布式锁官方文档](https://redis.io/docs/manual/patterns/distributed-locks/)
- [How to do distributed locking - Martin Kleppmann](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)

