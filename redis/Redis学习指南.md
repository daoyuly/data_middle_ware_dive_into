# Redis 学习指南

> 一份面向初学者的 Redis 完整学习文档

## 目录

1. [Redis 简介](#redis-简介)
2. [安装与配置](#安装与配置)
3. [数据类型](#数据类型)
4. [常用命令](#常用命令)
5. [持久化机制](#持久化机制)
6. [主从复制](#主从复制)
7. [哨兵模式](#哨兵模式)
8. [集群模式](#集群模式)
9. [过期策略](#过期策略)
10. [性能优化](#性能优化)
11. [实际应用场景](#实际应用场景)
12. [常见问题](#常见问题)

---

## Redis 简介

### 什么是 Redis？

Redis（Remote Dictionary Server）是一个开源的、基于内存的数据结构存储系统，可以用作：
- **数据库**：持久化存储数据
- **缓存**：高速缓存热点数据
- **消息中间件**：发布订阅、消息队列
- **分布式锁**：实现分布式协调

### 核心特性

- **高性能**：基于内存操作，读写速度极快（10万+ QPS）
- **丰富的数据类型**：支持字符串、列表、集合、有序集合、哈希、位图等
- **持久化**：支持 RDB 和 AOF 两种持久化方式
- **高可用**：支持主从复制、哨兵模式、集群模式
- **原子操作**：所有操作都是原子性的

### 适用场景

✅ **适合使用 Redis 的场景：**
- 缓存热点数据
- 会话存储（Session）
- 计数器
- 排行榜
- 消息队列
- 分布式锁
- 实时排行榜

❌ **不适合使用 Redis 的场景：**
- 存储大量冷数据
- 复杂的关系型数据查询
- 需要 ACID 事务的场景

---

## 安装与配置

### 安装 Redis

#### macOS
```bash
brew install redis
```

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# CentOS/RHEL
sudo yum install redis
```

#### Docker
```bash
docker run -d -p 6379:6379 --name redis redis:latest
```

### 启动 Redis

```bash
# 启动 Redis 服务
redis-server

# 启动 Redis 客户端
redis-cli

# 指定配置文件启动
redis-server /path/to/redis.conf
```

### 基本配置

主要配置文件：`redis.conf`

```conf
# 绑定 IP（0.0.0.0 表示所有 IP）
bind 0.0.0.0

# 端口号
port 6379

# 密码（生产环境必须设置）
requirepass your_password

# 持久化配置
save 900 1      # 900 秒内至少 1 个 key 变化则保存
save 300 10     # 300 秒内至少 10 个 key 变化则保存
save 60 10000   # 60 秒内至少 10000 个 key 变化则保存

# 最大内存
maxmemory 256mb

# 内存淘汰策略
maxmemory-policy allkeys-lru
```

---

## 数据类型

Redis 支持 5 种基本数据类型，每种类型都有其特定的使用场景。

### 1. String（字符串）

**特点：**
- 最基本的数据类型
- 最大可存储 512MB
- 二进制安全

**常用命令：**
```redis
SET key value          # 设置值
GET key                # 获取值
SETEX key seconds value # 设置值并指定过期时间
INCR key               # 自增 1
INCRBY key increment   # 自增指定值
DECR key               # 自减 1
APPEND key value       # 追加字符串
STRLEN key             # 获取字符串长度
```

**应用场景：**
- 缓存对象
- 计数器
- 分布式锁
- Session 存储

**示例：**
```redis
SET user:1001:name "张三"
GET user:1001:name
INCR article:1001:views
```

### 2. Hash（哈希）

**特点：**
- 类似 Java 的 HashMap
- 适合存储对象
- 每个 hash 可存储 2^32 - 1 个键值对

**常用命令：**
```redis
HSET key field value    # 设置字段值
HGET key field          # 获取字段值
HGETALL key             # 获取所有字段和值
HDEL key field          # 删除字段
HKEYS key               # 获取所有字段名
HVALS key               # 获取所有值
HINCRBY key field increment # 字段值自增
```

**应用场景：**
- 存储用户信息
- 购物车
- 对象属性缓存

**示例：**
```redis
HSET user:1001 name "张三" age 25 city "北京"
HGET user:1001 name
HGETALL user:1001
```

### 3. List（列表）

**特点：**
- 双向链表结构
- 支持从头部或尾部操作
- 可存储重复元素

**常用命令：**
```redis
LPUSH key value         # 从左边插入
RPUSH key value         # 从右边插入
LPOP key                # 从左边弹出
RPOP key                # 从右边弹出
LRANGE key start stop   # 获取指定范围元素
LLEN key                # 获取列表长度
LINDEX key index        # 获取指定索引元素
```

**应用场景：**
- 消息队列
- 最新消息列表
- 文章列表

**示例：**
```redis
LPUSH news:list "新闻1"
RPUSH news:list "新闻2"
LRANGE news:list 0 -1
```

### 4. Set（集合）

**特点：**
- 无序、不重复
- 支持集合运算（交集、并集、差集）
- 内部实现为哈希表

**常用命令：**
```redis
SADD key member         # 添加元素
SREM key member         # 删除元素
SMEMBERS key            # 获取所有元素
SISMEMBER key member    # 判断元素是否存在
SCARD key               # 获取元素个数
SINTER key1 key2        # 交集
SUNION key1 key2        # 并集
SDIFF key1 key2         # 差集
```

**应用场景：**
- 标签系统
- 共同关注
- 去重
- 随机推荐

**示例：**
```redis
SADD tags:article:1001 "技术" "Redis" "数据库"
SMEMBERS tags:article:1001
SINTER tags:article:1001 tags:article:1002
```

### 5. Sorted Set（有序集合）

**特点：**
- 有序、不重复
- 每个元素关联一个分数（score）
- 按分数排序

**常用命令：**
```redis
ZADD key score member   # 添加元素
ZREM key member         # 删除元素
ZRANGE key start stop   # 按排名获取元素
ZREVRANGE key start stop # 按排名倒序获取
ZSCORE key member       # 获取分数
ZRANK key member        # 获取排名
ZINCRBY key increment member # 增加分数
```

**应用场景：**
- 排行榜
- 延时队列
- 范围查询

**示例：**
```redis
ZADD leaderboard 100 "用户A"
ZADD leaderboard 200 "用户B"
ZREVRANGE leaderboard 0 9  # 获取前 10 名
```

### 其他数据类型

- **BitMap（位图）**：用于统计、布隆过滤器
- **HyperLogLog**：用于基数统计（去重计数）
- **GEO**：地理位置信息
- **Stream**：消息流（Redis 5.0+）

---

## 常用命令

### 键（Key）操作

```redis
KEYS pattern           # 查找匹配的键（生产环境慎用）
EXISTS key             # 判断键是否存在
DEL key                # 删除键
EXPIRE key seconds     # 设置过期时间
TTL key                # 查看剩余过期时间
PERSIST key            # 移除过期时间
TYPE key               # 查看键的类型
RENAME key newkey      # 重命名键
```

### 数据库操作

```redis
SELECT index           # 选择数据库（0-15）
DBSIZE                 # 查看当前数据库键数量
FLUSHDB                # 清空当前数据库
FLUSHALL               # 清空所有数据库
```

### 事务操作

```redis
MULTI                  # 开始事务
EXEC                   # 执行事务
DISCARD                # 取消事务
WATCH key              # 监视键
```

**注意：** Redis 事务不支持回滚，执行过程中即使某个命令失败，其他命令仍会执行。

### 发布订阅

```redis
PUBLISH channel message    # 发布消息
SUBSCRIBE channel          # 订阅频道
UNSUBSCRIBE channel        # 取消订阅
PSUBSCRIBE pattern         # 模式订阅
```

---

## 持久化机制

Redis 提供两种持久化方式：**RDB** 和 **AOF**。

### RDB（Redis Database）

**原理：**
- 在指定时间间隔内，将内存中的数据快照写入磁盘
- 生成一个压缩的二进制文件（dump.rdb）

**优点：**
- 文件小，恢复速度快
- 适合备份和灾难恢复
- 对性能影响小

**缺点：**
- 可能丢失最后一次快照后的数据
- 数据量大时，fork 子进程耗时

**配置：**
```conf
save 900 1      # 900 秒内至少 1 个 key 变化
save 300 10     # 300 秒内至少 10 个 key 变化
save 60 10000   # 60 秒内至少 10000 个 key 变化
```

**手动触发：**
```redis
SAVE              # 阻塞式保存
BGSAVE            # 后台异步保存
```

### AOF（Append Only File）

**原理：**
- 记录每个写操作命令
- 追加到 AOF 文件末尾
- 重启时重新执行 AOF 文件中的命令

**优点：**
- 数据丢失少（最多丢失 1 秒数据）
- 可读性强，便于分析

**缺点：**
- 文件较大
- 恢复速度较慢
- 对性能有一定影响

**配置：**
```conf
appendonly yes                    # 开启 AOF
appendfilename "appendonly.aof"   # AOF 文件名
appendfsync everysec              # 同步策略
# always: 每个命令都同步（最安全，性能最低）
# everysec: 每秒同步一次（推荐）
# no: 由操作系统决定（性能最高，可能丢失数据）
```

**AOF 重写：**
```redis
BGREWRITEAOF      # 后台重写 AOF 文件
```

### 混合持久化（Redis 4.0+）

结合 RDB 和 AOF 的优点：
- 使用 RDB 做全量备份
- 使用 AOF 记录增量数据

**配置：**
```conf
aof-use-rdb-preamble yes
```

---

## 主从复制

### 什么是主从复制？

主从复制是指将一台 Redis 服务器的数据复制到其他 Redis 服务器。前者称为主节点（Master），后者称为从节点（Slave）。

### 主从复制的作用

- **数据冗余**：数据备份
- **故障恢复**：主节点故障时，从节点可升级为主节点
- **读写分离**：主节点写，从节点读，提高性能
- **负载均衡**：多个从节点分担读压力

### 配置主从复制

#### 方式一：配置文件

**主节点（Master）配置：**
```conf
# redis-master.conf
port 6379
bind 0.0.0.0
```

**从节点（Slave）配置：**
```conf
# redis-slave.conf
port 6380
bind 0.0.0.0
replicaof 127.0.0.1 6379
# 或者使用旧版本命令
# slaveof 127.0.0.1 6379
```

#### 方式二：命令行

```redis
# 在从节点执行
REPLICAOF 127.0.0.1 6379

# 取消复制
REPLICAOF NO ONE
```

### 主从复制流程

1. **建立连接**：从节点向主节点发送 `PSYNC` 命令
2. **全量复制**：主节点执行 `BGSAVE` 生成 RDB 文件，发送给从节点
3. **增量复制**：主节点将后续的写命令发送给从节点
4. **持续同步**：主节点持续将写命令同步到从节点

### 主从复制的问题

- **数据延迟**：从节点数据可能滞后
- **主节点单点故障**：需要手动切换
- **复制中断**：网络问题可能导致复制中断

**解决方案：** 使用哨兵模式（Sentinel）

---

## 哨兵模式

### 什么是哨兵模式？

哨兵（Sentinel）是 Redis 的高可用解决方案，用于监控主从节点，并在主节点故障时自动进行故障转移。

### 哨兵的功能

- **监控**：监控主从节点是否正常运行
- **通知**：当节点故障时，通知管理员
- **自动故障转移**：主节点故障时，自动将从节点升级为主节点
- **配置提供者**：客户端可以从哨兵获取主节点地址

### 配置哨兵

**创建哨兵配置文件：**
```conf
# sentinel.conf
port 26379
sentinel monitor mymaster 127.0.0.1 6379 2
sentinel down-after-milliseconds mymaster 5000
sentinel parallel-syncs mymaster 1
sentinel failover-timeout mymaster 10000
```

**参数说明：**
- `sentinel monitor mymaster 127.0.0.1 6379 2`：监控名为 mymaster 的主节点，至少需要 2 个哨兵同意才能判定故障
- `down-after-milliseconds`：多少毫秒无响应判定为故障
- `parallel-syncs`：故障转移时，同时向新主节点同步的从节点数量
- `failover-timeout`：故障转移超时时间

**启动哨兵：**
```bash
redis-sentinel sentinel.conf
# 或
redis-server sentinel.conf --sentinel
```

### 哨兵架构

```
         Sentinel1
            |
Master <----+----> Slave1
            |
         Sentinel2
            |
         Slave2
```

### 故障转移流程

1. 哨兵检测到主节点故障
2. 多个哨兵投票确认主节点故障
3. 选举新的主节点（通常选择数据最新的从节点）
4. 将从节点指向新的主节点
5. 通知客户端新的主节点地址

---

## 集群模式

### 什么是集群模式？

Redis 集群是 Redis 的分布式解决方案，通过数据分片（Sharding）实现水平扩展。

### 集群的特点

- **数据分片**：数据分散在多个节点
- **高可用**：每个分片都有主从复制
- **无中心化**：所有节点平等
- **自动故障转移**：节点故障时自动切换

### 数据分片

Redis 集群使用**哈希槽（Hash Slot）**进行数据分片：
- 共有 16384 个哈希槽
- 每个键通过 `CRC16(key) % 16384` 计算所属槽
- 每个节点负责一部分槽

### 配置集群

**创建集群配置文件：**
```conf
# redis-7000.conf
port 7000
cluster-enabled yes
cluster-config-file nodes-7000.conf
cluster-node-timeout 5000
appendonly yes
```

**启动多个节点：**
```bash
redis-server redis-7000.conf
redis-server redis-7001.conf
redis-server redis-7002.conf
redis-server redis-7003.conf
redis-server redis-7004.conf
redis-server redis-7005.conf
```

**创建集群：**
```bash
redis-cli --cluster create \
  127.0.0.1:7000 127.0.0.1:7001 127.0.0.1:7002 \
  127.0.0.1:7003 127.0.0.1:7004 127.0.0.1:7005 \
  --cluster-replicas 1
```

### 集群操作

```redis
# 连接集群
redis-cli -c -p 7000

# 查看集群信息
CLUSTER INFO

# 查看节点信息
CLUSTER NODES

# 查看槽分配
CLUSTER SLOTS
```

### 集群的限制

- 不支持多数据库（只能使用 db0）
- 不支持批量操作（如 MSET），除非所有 key 在同一槽
- 事务操作要求所有 key 在同一槽
- 不支持某些复杂命令

---

## 过期策略

### TTL（Time To Live）

Redis 可以为键设置过期时间，过期后键会被自动删除。

**设置过期时间：**
```redis
EXPIRE key seconds        # 设置过期时间（秒）
PEXPIRE key milliseconds  # 设置过期时间（毫秒）
SETEX key seconds value   # 设置值并指定过期时间
TTL key                   # 查看剩余过期时间
PTTL key                  # 查看剩余过期时间（毫秒）
```

### 过期删除策略

Redis 使用**两种策略**结合的方式删除过期键：

#### 1. 惰性删除（Lazy Expiration）

- **时机**：访问键时检查是否过期
- **优点**：对 CPU 友好，不会浪费资源
- **缺点**：过期键可能长期占用内存

#### 2. 定期删除（Periodic Expiration）

- **时机**：定期扫描过期键并删除
- **流程**：
  1. 随机抽取 20 个键检查
  2. 删除其中过期的键
  3. 如果过期键比例超过 25%，重复步骤 1
- **优点**：可以及时清理过期键
- **缺点**：可能漏掉一些过期键

### 内存淘汰策略

当内存不足时，Redis 会根据配置的策略淘汰数据：

```conf
maxmemory-policy allkeys-lru
```

**可选策略：**
- `noeviction`：不淘汰，写入操作报错（默认）
- `allkeys-lru`：从所有键中淘汰最近最少使用的
- `volatile-lru`：从设置了过期时间的键中淘汰最近最少使用的
- `allkeys-random`：从所有键中随机淘汰
- `volatile-random`：从设置了过期时间的键中随机淘汰
- `volatile-ttl`：从设置了过期时间的键中淘汰即将过期的
- `volatile-lfu`：从设置了过期时间的键中淘汰最不经常使用的（Redis 4.0+）
- `allkeys-lfu`：从所有键中淘汰最不经常使用的（Redis 4.0+）

**推荐配置：**
- 缓存场景：`allkeys-lru`
- 持久化场景：`noeviction`

---

## 性能优化

### 1. 合理使用数据类型

- 小对象用 String，大对象用 Hash
- 需要排序用 Sorted Set
- 需要去重用 Set
- 需要队列用 List

### 2. 避免大 Key

**大 Key 的问题：**
- 网络传输慢
- 内存占用大
- 阻塞操作时间长

**解决方案：**
- 拆分大 Key
- 使用 Hash 存储对象
- 定期清理无用数据

### 3. 批量操作

```redis
# 使用 Pipeline
MULTI
SET key1 value1
SET key2 value2
SET key3 value3
EXEC

# 使用 MSET（注意：集群模式下有限制）
MSET key1 value1 key2 value2 key3 value3
```

### 4. 避免使用 KEYS 命令

```redis
# ❌ 生产环境禁用
KEYS *

# ✅ 使用 SCAN
SCAN 0 MATCH pattern COUNT 100
```

### 5. 合理设置过期时间

- 避免大量键同时过期（缓存雪崩）
- 使用随机过期时间
- 定期检查过期键

### 6. 连接池配置

```python
# Python 示例
import redis

pool = redis.ConnectionPool(
    host='localhost',
    port=6379,
    max_connections=50,
    decode_responses=True
)
r = redis.Redis(connection_pool=pool)
```

### 7. 持久化优化

- 根据业务需求选择 RDB 或 AOF
- 合理设置 save 参数
- 使用混合持久化

### 8. 网络优化

- 使用 Pipeline 减少网络往返
- 使用连接池复用连接
- 避免频繁创建连接

---

## 实际应用场景

### 1. 缓存

**场景：** 缓存热点数据，减少数据库压力

```python
# Python 示例
import redis
import json

r = redis.Redis(host='localhost', port=6379)

def get_user(user_id):
    # 先查缓存
    cache_key = f"user:{user_id}"
    user_data = r.get(cache_key)
    
    if user_data:
        return json.loads(user_data)
    
    # 缓存未命中，查数据库
    user_data = query_database(user_id)
    
    # 写入缓存，设置过期时间
    r.setex(cache_key, 3600, json.dumps(user_data))
    
    return user_data
```

### 2. 分布式锁

**场景：** 防止并发操作导致数据不一致

```python
import redis
import time
import uuid

r = redis.Redis(host='localhost', port=6379)

def acquire_lock(lock_key, timeout=10):
    """获取分布式锁"""
    identifier = str(uuid.uuid4())
    end = time.time() + timeout
    
    while time.time() < end:
        if r.set(lock_key, identifier, nx=True, ex=timeout):
            return identifier
        time.sleep(0.001)
    
    return False

def release_lock(lock_key, identifier):
    """释放分布式锁"""
    pipe = r.pipeline(True)
    while True:
        try:
            pipe.watch(lock_key)
            if pipe.get(lock_key) == identifier:
                pipe.multi()
                pipe.delete(lock_key)
                pipe.execute()
                return True
            pipe.unwatch()
            break
        except redis.WatchError:
            pass
    return False
```

### 3. 计数器

**场景：** 文章阅读量、点赞数等

```redis
INCR article:1001:views
INCRBY article:1001:likes 1
```

### 4. 排行榜

**场景：** 游戏排行榜、热门文章等

```redis
# 添加分数
ZADD leaderboard 100 "用户A"
ZADD leaderboard 200 "用户B"
ZADD leaderboard 150 "用户C"

# 获取前 10 名
ZREVRANGE leaderboard 0 9 WITHSCORES

# 获取用户排名
ZREVRANK leaderboard "用户A"
```

### 5. 消息队列

**场景：** 异步任务处理

```python
# 生产者
r.lpush('task_queue', json.dumps(task_data))

# 消费者
while True:
    task = r.brpop('task_queue', timeout=10)
    if task:
        process_task(json.loads(task[1]))
```

### 6. 会话存储

**场景：** 用户登录状态

```python
# 存储 Session
session_id = generate_session_id()
r.setex(f"session:{session_id}", 3600, json.dumps(user_info))

# 获取 Session
user_info = r.get(f"session:{session_id}")
```

### 7. 布隆过滤器

**场景：** 防止缓存穿透

```python
# 使用 Redis 的 BitMap 实现简单的布隆过滤器
def add_to_bloom(key, value):
    hash1 = hash(value) % 10000
    hash2 = hash(value + "salt") % 10000
    r.setbit(key, hash1, 1)
    r.setbit(key, hash2, 1)

def exists_in_bloom(key, value):
    hash1 = hash(value) % 10000
    hash2 = hash(value + "salt") % 10000
    return r.getbit(key, hash1) and r.getbit(key, hash2)
```

---

## 常见问题

### 1. 缓存穿透

**问题：** 查询不存在的数据，导致请求直接打到数据库

**解决方案：**
- 对不存在的数据也进行缓存（设置较短的过期时间）
- 使用布隆过滤器
- 参数校验，过滤无效请求

### 2. 缓存雪崩

**问题：** 大量缓存同时过期，导致请求直接打到数据库

**解决方案：**
- 设置随机过期时间
- 使用多级缓存
- 热点数据永不过期
- 熔断降级

### 3. 缓存击穿

**问题：** 热点 key 过期，大量请求同时访问数据库

**解决方案：**
- 热点数据永不过期
- 使用分布式锁，只允许一个线程重建缓存
- 提前异步刷新缓存

### 4. 主从复制延迟

**问题：** 从节点数据可能滞后于主节点

**解决方案：**
- 读写分离时，对一致性要求高的数据从主节点读
- 使用哨兵模式监控延迟
- 优化网络环境

### 5. 内存不足

**问题：** Redis 内存使用达到上限

**解决方案：**
- 增加内存
- 优化数据结构
- 设置合理的过期时间
- 使用内存淘汰策略
- 分片存储

### 6. 持久化导致性能下降

**问题：** AOF 或 RDB 持久化影响性能

**解决方案：**
- 使用混合持久化
- 调整持久化策略
- 使用 SSD 存储
- 在从节点进行持久化

### 7. 大量过期键清理不及时

**问题：** 过期键占用内存

**解决方案：**
- 调整 `hz` 参数（提高定期删除频率）
- 手动触发清理
- 使用 `volatile-ttl` 淘汰策略

### 8. 集群模式下批量操作失败

**问题：** MSET、MGET 等批量操作在集群模式下可能失败

**解决方案：**
- 使用 Pipeline
- 确保所有 key 在同一槽（使用 Hash Tag）
- 使用事务（要求所有 key 在同一槽）

---

## 学习路径建议

### 初级阶段（1-2 周）

1. ✅ 安装 Redis，熟悉基本命令
2. ✅ 掌握 5 种基本数据类型
3. ✅ 理解持久化机制（RDB、AOF）
4. ✅ 了解过期策略和内存淘汰

### 中级阶段（2-4 周）

1. ✅ 配置主从复制
2. ✅ 使用哨兵模式实现高可用
3. ✅ 性能优化实践
4. ✅ 实际项目应用（缓存、分布式锁等）

### 高级阶段（1-2 个月）

1. ✅ 配置和管理 Redis 集群
2. ✅ 深入理解 Redis 源码
3. ✅ 解决生产环境问题
4. ✅ 性能调优和监控

---

## 推荐资源

### 官方文档
- [Redis 官方文档](https://redis.io/documentation)
- [Redis 命令参考](https://redis.io/commands)

### 书籍
- 《Redis 设计与实现》
- 《Redis 开发与运维》

### 工具
- **RedisInsight**：Redis 可视化工具
- **redis-cli**：命令行工具
- **redis-benchmark**：性能测试工具

### 监控工具
- **Redis Exporter**：Prometheus 监控
- **RedisLive**：Web 监控界面

---

## 总结

Redis 是一个功能强大、性能优异的内存数据库，掌握 Redis 对于后端开发非常重要。学习 Redis 需要：

1. **理论结合实践**：理解原理的同时多动手操作
2. **循序渐进**：从基础数据类型到高级特性
3. **关注生产环境**：了解实际应用场景和常见问题
4. **持续学习**：关注 Redis 新版本和新特性

希望这份文档能帮助你快速入门 Redis，并在实际项目中灵活运用！

---

**最后更新：** 2024年

**作者：** Redis 资深工程师

