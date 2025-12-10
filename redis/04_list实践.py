#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
List 类型深入实践
Day 4: 学习 List 类型的所有操作和应用场景
"""

import redis
import json
import time
import threading

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def exercise_1_list_basic():
    """练习1: List 基本操作"""
    print_section("练习1: List 基本操作")
    
    # LPUSH (从左边插入)
    r.lpush('list1', 'a', 'b', 'c')
    print("✅ LPUSH list1 'a', 'b', 'c' (从左边插入)")
    
    # 查看列表
    items = r.lrange('list1', 0, -1)
    print(f"✅ LRANGE list1 0 -1: {items} (应该是 ['c', 'b', 'a'])")
    
    # RPUSH (从右边插入)
    r.rpush('list1', 'd', 'e')
    print("✅ RPUSH list1 'd', 'e' (从右边插入)")
    
    items = r.lrange('list1', 0, -1)
    print(f"✅ LRANGE list1 0 -1: {items}")
    
    # LPOP (从左边弹出)
    left_item = r.lpop('list1')
    print(f"✅ LPOP list1: {left_item} (应该是 'c')")
    
    # RPOP (从右边弹出)
    right_item = r.rpop('list1')
    print(f"✅ RPOP list1: {right_item} (应该是 'e')")
    
    items = r.lrange('list1', 0, -1)
    print(f"✅ 弹出后列表: {items}")
    
    # 清理
    r.delete('list1')
    
    return True

def exercise_2_list_range():
    """练习2: List 范围操作"""
    print_section("练习2: List 范围操作")
    
    # 创建列表
    r.rpush('list2', 'a', 'b', 'c', 'd', 'e', 'f')
    print("✅ 创建列表: ['a', 'b', 'c', 'd', 'e', 'f']")
    
    # LRANGE (获取范围)
    all_items = r.lrange('list2', 0, -1)
    print(f"✅ LRANGE 0 -1 (全部): {all_items}")
    
    first_three = r.lrange('list2', 0, 2)
    print(f"✅ LRANGE 0 2 (前3个): {first_three}")
    
    last_two = r.lrange('list2', -2, -1)
    print(f"✅ LRANGE -2 -1 (最后2个): {last_two}")
    
    # LINDEX (获取指定索引的元素)
    first = r.lindex('list2', 0)
    last = r.lindex('list2', -1)
    middle = r.lindex('list2', 2)
    print(f"✅ LINDEX 0: {first}, LINDEX -1: {last}, LINDEX 2: {middle}")
    
    # LLEN (获取列表长度)
    length = r.llen('list2')
    print(f"✅ LLEN list2: {length}")
    
    # 清理
    r.delete('list2')
    
    return True

def exercise_3_list_modify():
    """练习3: List 修改操作"""
    print_section("练习3: List 修改操作")
    
    # 创建列表
    r.rpush('list3', 'a', 'b', 'c', 'b', 'd', 'b')
    print("✅ 创建列表: ['a', 'b', 'c', 'b', 'd', 'b']")
    
    # LSET (设置指定索引的值)
    r.lset('list3', 1, 'x')
    items = r.lrange('list3', 0, -1)
    print(f"✅ LSET 1 'x' 后: {items}")
    
    # LINSERT (在指定元素前后插入)
    r.linsert('list3', 'BEFORE', 'c', 'before_c')
    r.linsert('list3', 'AFTER', 'c', 'after_c')
    items = r.lrange('list3', 0, -1)
    print(f"✅ LINSERT 后: {items}")
    
    # LREM (删除指定数量的元素)
    # count > 0: 从左边开始删除 count 个
    # count < 0: 从右边开始删除 |count| 个
    # count = 0: 删除所有
    r.rpush('list3_rem', 'a', 'b', 'b', 'c', 'b')
    print(f"✅ 创建列表: {r.lrange('list3_rem', 0, -1)}")
    
    removed = r.lrem('list3_rem', 2, 'b')  # 从左边删除2个 'b'
    print(f"✅ LREM 删除2个 'b': 删除了 {removed} 个")
    print(f"✅ 删除后列表: {r.lrange('list3_rem', 0, -1)}")
    
    # LTRIM (保留指定范围，删除其他)
    r.rpush('list3_trim', 'a', 'b', 'c', 'd', 'e', 'f')
    r.ltrim('list3_trim', 1, 4)  # 只保留索引 1-4
    items = r.lrange('list3_trim', 0, -1)
    print(f"✅ LTRIM 1 4 后: {items}")
    
    # 清理
    r.delete('list3', 'list3_rem', 'list3_trim')
    
    return True

def exercise_4_list_blocking():
    """练习4: List 阻塞操作（用于消息队列）"""
    print_section("练习4: List 阻塞操作")
    
    # BLPOP/BRPOP (阻塞式弹出)
    # 如果列表为空，会阻塞等待，直到有元素或超时
    
    def producer():
        """生产者：添加消息"""
        time.sleep(1)  # 等待消费者准备好
        for i in range(5):
            r.lpush('queue', f'message_{i}')
            print(f"📤 生产者发送: message_{i}")
            time.sleep(0.5)
    
    def consumer():
        """消费者：阻塞式接收消息"""
        print("📥 消费者等待消息...")
        for i in range(5):
            # BLPOP: 从左边阻塞弹出，超时时间5秒
            result = r.blpop('queue', timeout=5)
            if result:
                queue_name, message = result
                print(f"📥 消费者接收: {message}")
            else:
                print("⏰ 超时，未收到消息")
    
    # 启动生产者和消费者
    print("--- 启动生产者和消费者 ---")
    producer_thread = threading.Thread(target=producer)
    consumer_thread = threading.Thread(target=consumer)
    
    consumer_thread.start()
    producer_thread.start()
    
    consumer_thread.join()
    producer_thread.join()
    
    print("✅ 阻塞操作演示完成")
    
    # 清理
    r.delete('queue')
    
    return True

def exercise_5_message_queue():
    """练习5: 实现简单的消息队列"""
    print_section("练习5: 实现简单的消息队列")
    
    class SimpleQueue:
        """简单的消息队列实现"""
        
        def __init__(self, name, redis_client):
            self.name = name
            self.r = redis_client
        
        def push(self, message):
            """推送消息到队列"""
            self.r.lpush(self.name, json.dumps(message))
            print(f"📤 推送消息: {message}")
        
        def pop(self, timeout=0):
            """从队列弹出消息"""
            if timeout > 0:
                result = self.r.brpop(self.name, timeout=timeout)
                if result:
                    _, data = result
                    return json.loads(data)
                return None
            else:
                data = self.r.rpop(self.name)
                return json.loads(data) if data else None
        
        def size(self):
            """获取队列长度"""
            return self.r.llen(self.name)
    
    # 测试消息队列
    queue = SimpleQueue('task_queue', r)
    
    print("\n--- 推送消息 ---")
    queue.push({'task_id': 1, 'action': 'send_email', 'to': 'user@example.com'})
    queue.push({'task_id': 2, 'action': 'process_data', 'data': [1, 2, 3]})
    queue.push({'task_id': 3, 'action': 'backup', 'path': '/data'})
    
    print(f"\n--- 队列长度: {queue.size()} ---")
    
    print("\n--- 消费消息 ---")
    while True:
        message = queue.pop()
        if message:
            print(f"📥 消费消息: {message}")
        else:
            print("✅ 队列为空")
            break
    
    return True

def exercise_6_recent_messages():
    """练习6: 实现最新消息列表"""
    print_section("练习6: 实现最新消息列表")
    
    def add_message(user_id, message):
        """添加消息到用户的消息列表"""
        key = f'messages:{user_id}'
        message_data = {
            'content': message,
            'timestamp': time.time()
        }
        # 从左边插入，最新的在前面
        r.lpush(key, json.dumps(message_data))
        # 只保留最近 50 条消息
        r.ltrim(key, 0, 49)
        print(f"✅ 添加消息: {message}")
    
    def get_recent_messages(user_id, count=10):
        """获取最近的消息"""
        key = f'messages:{user_id}'
        messages = r.lrange(key, 0, count - 1)
        return [json.loads(msg) for msg in messages]
    
    # 测试最新消息列表
    user_id = 5001
    
    print("\n--- 添加消息 ---")
    for i in range(15):
        add_message(user_id, f'消息 {i+1}')
        time.sleep(0.1)
    
    print("\n--- 获取最近 10 条消息 ---")
    recent = get_recent_messages(user_id, 10)
    for i, msg in enumerate(recent, 1):
        print(f"  {i}. {msg['content']} (时间: {msg['timestamp']:.2f})")
    
    # 查看列表长度
    length = r.llen(f'messages:{user_id}')
    print(f"\n✅ 消息列表长度: {length} (最多保留50条)")
    
    # 清理
    r.delete(f'messages:{user_id}')
    
    return True

def exercise_7_article_list():
    """练习7: 实现文章列表（分页）"""
    print_section("练习7: 实现文章列表（分页）")
    
    def add_article(article_id, title):
        """添加文章到列表"""
        article = {
            'id': article_id,
            'title': title,
            'timestamp': time.time()
        }
        # 从左边插入，最新的在前面
        r.lpush('articles', json.dumps(article))
        print(f"✅ 添加文章: {title}")
    
    def get_articles(page=1, page_size=5):
        """分页获取文章列表"""
        start = (page - 1) * page_size
        end = start + page_size - 1
        articles = r.lrange('articles', start, end)
        return [json.loads(article) for article in articles]
    
    def get_total_pages(page_size=5):
        """获取总页数"""
        total = r.llen('articles')
        return (total + page_size - 1) // page_size
    
    # 测试文章列表
    print("\n--- 添加文章 ---")
    for i in range(12):
        add_article(1000 + i, f'文章标题 {i+1}')
    
    print(f"\n--- 总文章数: {r.llen('articles')} ---")
    
    print("\n--- 第1页（每页5条）---")
    page1 = get_articles(1, 5)
    for article in page1:
        print(f"  [{article['id']}] {article['title']}")
    
    print("\n--- 第2页（每页5条）---")
    page2 = get_articles(2, 5)
    for article in page2:
        print(f"  [{article['id']}] {article['title']}")
    
    total_pages = get_total_pages(5)
    print(f"\n✅ 总页数: {total_pages}")
    
    # 清理
    r.delete('articles')
    
    return True

def exercise_8_stack_and_queue():
    """练习8: 栈和队列的实现对比"""
    print_section("练习8: 栈和队列的实现")
    
    print("--- 栈（Stack）- 后进先出（LIFO）---")
    print("使用 LPUSH + LPOP 或 RPUSH + RPOP")
    
    # 栈：使用 LPUSH + LPOP
    r.lpush('stack', 'a', 'b', 'c')
    print(f"✅ 入栈顺序: a -> b -> c")
    print(f"✅ 当前栈: {r.lrange('stack', 0, -1)}")
    
    item1 = r.lpop('stack')
    item2 = r.lpop('stack')
    item3 = r.lpop('stack')
    print(f"✅ 出栈顺序: {item1} -> {item2} -> {item3} (后进先出)")
    
    print("\n--- 队列（Queue）- 先进先出（FIFO）---")
    print("使用 LPUSH + RPOP 或 RPUSH + LPOP")
    
    # 队列：使用 LPUSH + RPOP
    r.lpush('queue', 'a', 'b', 'c')
    print(f"✅ 入队顺序: a -> b -> c")
    print(f"✅ 当前队列: {r.lrange('queue', 0, -1)}")
    
    item1 = r.rpop('queue')
    item2 = r.rpop('queue')
    item3 = r.rpop('queue')
    print(f"✅ 出队顺序: {item1} -> {item2} -> {item3} (先进先出)")
    
    print("\n--- 总结 ---")
    print("栈（LIFO）:")
    print("  - LPUSH + LPOP (或 RPUSH + RPOP)")
    print("  - 后进先出")
    print("\n队列（FIFO）:")
    print("  - LPUSH + RPOP (或 RPUSH + LPOP)")
    print("  - 先进先出")
    print("\n阻塞队列:")
    print("  - LPUSH + BRPOP (或 RPUSH + BLPOP)")
    print("  - 支持阻塞等待，适合消息队列")
    
    # 清理
    r.delete('stack', 'queue')
    
    return True

def exercise_9_list_operations():
    """练习9: List 高级操作"""
    print_section("练习9: List 高级操作")
    
    # RPOPLPUSH (从右边弹出，从左边推入另一个列表)
    r.rpush('source', 'a', 'b', 'c')
    r.rpush('target', 'x', 'y')
    
    print(f"✅ 源列表: {r.lrange('source', 0, -1)}")
    print(f"✅ 目标列表: {r.lrange('target', 0, -1)}")
    
    item = r.rpoplpush('source', 'target')
    print(f"✅ RPOPLPUSH: 从 source 弹出 '{item}' 并推入 target")
    
    print(f"✅ 源列表: {r.lrange('source', 0, -1)}")
    print(f"✅ 目标列表: {r.lrange('target', 0, -1)}")
    
    # BRPOPLPUSH (阻塞式 RPOPLPUSH)
    print("\n--- BRPOPLPUSH (阻塞式) ---")
    print("如果源列表为空，会阻塞等待")
    
    # 清理
    r.delete('source', 'target')
    
    return True

def exercise_10_practical_example():
    """练习10: 实际应用 - 任务队列系统"""
    print_section("练习10: 实际应用 - 任务队列系统")
    
    class TaskQueue:
        """任务队列系统"""
        
        def __init__(self, name, redis_client):
            self.name = name
            self.processing_name = f'{name}:processing'  # 处理中的任务
            self.r = redis_client
        
        def add_task(self, task_data):
            """添加任务"""
            task = {
                'id': int(time.time() * 1000),  # 使用时间戳作为ID
                'data': task_data,
                'created_at': time.time()
            }
            self.r.lpush(self.name, json.dumps(task))
            print(f"✅ 添加任务: {task['id']}")
            return task['id']
        
        def get_task(self, timeout=5):
            """获取任务（阻塞式）"""
            result = self.r.brpop(self.name, timeout=timeout)
            if result:
                _, task_json = result
                task = json.loads(task_json)
                # 将任务移到处理中队列
                self.r.lpush(self.processing_name, task_json)
                print(f"📥 获取任务: {task['id']}")
                return task
            return None
        
        def complete_task(self, task_id):
            """完成任务"""
            # 从处理中队列移除
            tasks = self.r.lrange(self.processing_name, 0, -1)
            for task_json in tasks:
                task = json.loads(task_json)
                if task['id'] == task_id:
                    self.r.lrem(self.processing_name, 1, task_json)
                    print(f"✅ 完成任务: {task_id}")
                    return True
            return False
        
        def get_queue_size(self):
            """获取队列大小"""
            return {
                'pending': self.r.llen(self.name),
                'processing': self.r.llen(self.processing_name)
            }
    
    # 测试任务队列
    task_queue = TaskQueue('tasks', r)
    
    print("\n--- 添加任务 ---")
    task_queue.add_task({'type': 'email', 'to': 'user1@example.com'})
    task_queue.add_task({'type': 'sms', 'to': '13800138000'})
    task_queue.add_task({'type': 'notification', 'user_id': 1001})
    
    print("\n--- 队列状态 ---")
    size = task_queue.get_queue_size()
    print(f"待处理: {size['pending']}, 处理中: {size['processing']}")
    
    print("\n--- 处理任务 ---")
    task1 = task_queue.get_task()
    if task1:
        print(f"处理任务: {task1['data']}")
        time.sleep(0.5)  # 模拟处理
        task_queue.complete_task(task1['id'])
    
    task2 = task_queue.get_task()
    if task2:
        print(f"处理任务: {task2['data']}")
        task_queue.complete_task(task2['id'])
    
    print("\n--- 最终队列状态 ---")
    size = task_queue.get_queue_size()
    print(f"待处理: {size['pending']}, 处理中: {size['processing']}")
    
    # 清理
    r.delete('tasks', 'tasks:processing')
    
    return True

def exercise_11_prevent_duplicate_consumption():
    """练习11: 防止消息重复消费"""
    print_section("练习11: 防止消息重复消费")
    
    print("""
防止消息重复消费的常见方法：
1. 消息唯一ID + 已处理记录（使用 Set 或 Hash）
2. 使用 BRPOPLPUSH 原子操作（将消息移到处理队列）
3. 幂等性设计（确保操作可重复执行）
4. 消息确认机制（处理完成后确认）
    """)
    
    class ReliableQueue:
        """可靠的消息队列，防止重复消费"""
        
        def __init__(self, name, redis_client):
            self.name = name
            self.processing_name = f'{name}:processing'  # 处理中的消息
            self.processed_name = f'{name}:processed'    # 已处理的消息ID集合
            self.r = redis_client
        
        def push(self, message_data, message_id=None):
            """推送消息，自动生成唯一ID"""
            if message_id is None:
                # 使用时间戳 + 随机数生成唯一ID
                import random
                message_id = f"{int(time.time() * 1000000)}_{random.randint(1000, 9999)}"
            
            message = {
                'id': message_id,
                'data': message_data,
                'created_at': time.time()
            }
            self.r.lpush(self.name, json.dumps(message))
            print(f"📤 推送消息 ID: {message_id}")
            return message_id
        
        def pop_with_duplicate_check(self, timeout=5):
            """方法1: 使用消息ID + Set 防止重复消费"""
            result = self.r.brpop(self.name, timeout=timeout)
            if result:
                _, message_json = result
                message = json.loads(message_json)
                message_id = message['id']
                
                # 检查是否已处理过
                if self.r.sismember(self.processed_name, message_id):
                    print(f"⚠️  消息 {message_id} 已处理过，跳过")
                    return None
                
                # 标记为处理中（使用 Set 记录）
                self.r.sadd(self.processed_name, message_id)
                # 同时保存到处理队列（用于故障恢复）
                self.r.lpush(self.processing_name, message_json)
                
                print(f"📥 获取消息 ID: {message_id} (已标记为处理中)")
                return message
            return None
        
        def pop_with_atomic_move(self, timeout=5):
            """方法2: 使用 BRPOPLPUSH 原子操作防止重复消费"""
            # BRPOPLPUSH: 原子性地从源队列弹出并推入目标队列
            message_json = self.r.brpoplpush(self.name, self.processing_name, timeout=timeout)
            if message_json:
                message = json.loads(message_json)
                message_id = message['id']
                
                # 检查是否已处理过
                if self.r.sismember(self.processed_name, message_id):
                    print(f"⚠️  消息 {message_id} 已处理过，从处理队列移除")
                    self.r.lrem(self.processing_name, 1, message_json)
                    return None
                
                print(f"📥 获取消息 ID: {message_id} (已原子性移到处理队列)")
                return message
            return None
        
        def confirm_processed(self, message_id):
            """确认消息已处理完成"""
            # 从处理队列移除
            tasks = self.r.lrange(self.processing_name, 0, -1)
            for task_json in tasks:
                task = json.loads(task_json)
                if task['id'] == message_id:
                    self.r.lrem(self.processing_name, 1, task_json)
                    # 已处理记录保留（可选：设置过期时间）
                    # self.r.expire(self.processed_name, 86400)  # 24小时后过期
                    print(f"✅ 确认消息已处理: {message_id}")
                    return True
            return False
        
        def recover_failed_messages(self):
            """恢复处理失败的消息（从处理队列移回主队列）"""
            tasks = self.r.lrange(self.processing_name, 0, -1)
            recovered = 0
            for task_json in tasks:
                task = json.loads(task_json)
                # 检查处理时间，如果超过一定时间未完成，认为失败
                if time.time() - task.get('created_at', 0) > 300:  # 5分钟超时
                    self.r.lrem(self.processing_name, 1, task_json)
                    self.r.lpush(self.name, task_json)
                    recovered += 1
                    print(f"🔄 恢复失败消息: {task['id']}")
            return recovered
        
        def get_stats(self):
            """获取队列统计信息"""
            return {
                'pending': self.r.llen(self.name),
                'processing': self.r.llen(self.processing_name),
                'processed_count': self.r.scard(self.processed_name)
            }
    
    # 测试防止重复消费
    queue = ReliableQueue('reliable_queue', r)
    
    print("\n--- 测试场景1: 消息ID去重 ---")
    # 推送消息
    msg_id1 = queue.push({'action': 'send_email', 'to': 'user1@example.com'})
    msg_id2 = queue.push({'action': 'send_sms', 'to': '13800138000'})
    
    # 第一次消费
    print("\n--- 第一次消费 ---")
    msg1 = queue.pop_with_duplicate_check()
    if msg1:
        print(f"处理消息: {msg1['data']}")
        queue.confirm_processed(msg1['id'])
    
    # 模拟消息重新入队（网络问题导致）
    print("\n--- 模拟消息重新入队（网络问题）---")
    queue.push({'action': 'send_email', 'to': 'user1@example.com'}, message_id=msg_id1)
    
    # 第二次消费（应该被去重）
    print("\n--- 第二次消费（应该被去重）---")
    msg_dup = queue.pop_with_duplicate_check()
    if msg_dup is None:
        print("✅ 成功防止重复消费！")
    
    print("\n--- 测试场景2: 使用原子操作 BRPOPLPUSH ---")
    queue2 = ReliableQueue('reliable_queue2', r)
    
    # 推送消息
    queue2.push({'action': 'process_order', 'order_id': 1001})
    queue2.push({'action': 'process_order', 'order_id': 1002})
    
    # 使用原子操作消费
    print("\n--- 使用原子操作消费 ---")
    msg1 = queue2.pop_with_atomic_move()
    if msg1:
        print(f"处理消息: {msg1['data']}")
        # 模拟处理时间
        time.sleep(0.5)
        queue2.confirm_processed(msg1['id'])
    
    msg2 = queue2.pop_with_atomic_move()
    if msg2:
        print(f"处理消息: {msg2['data']}")
        queue2.confirm_processed(msg2['id'])
    
    print("\n--- 队列统计 ---")
    stats = queue2.get_stats()
    print(f"待处理: {stats['pending']}, 处理中: {stats['processing']}, 已处理: {stats['processed_count']}")
    
    print("\n--- 测试场景3: 幂等性处理示例 ---")
    class IdempotentProcessor:
        """幂等性处理器示例"""
        
        def __init__(self, redis_client):
            self.r = redis_client
            self.processed_key = 'processed:operations'
        
        def process_with_idempotency(self, operation_id, operation_data):
            """幂等性处理：相同ID的操作只执行一次"""
            # 检查是否已处理
            if self.r.sismember(self.processed_key, operation_id):
                print(f"⚠️  操作 {operation_id} 已执行过，跳过（幂等性保证）")
                return {'status': 'skipped', 'reason': 'already_processed'}
            
            # 执行操作
            print(f"✅ 执行操作: {operation_id} - {operation_data}")
            
            # 标记为已处理
            self.r.sadd(self.processed_key, operation_id)
            
            return {'status': 'success', 'operation_id': operation_id}
    
    processor = IdempotentProcessor(r)
    
    # 第一次执行
    result1 = processor.process_with_idempotency('op_001', {'action': 'deduct_balance', 'amount': 100})
    print(f"结果: {result1}")
    
    # 重复执行（应该被跳过）
    result2 = processor.process_with_idempotency('op_001', {'action': 'deduct_balance', 'amount': 100})
    print(f"结果: {result2}")
    
    print("\n--- 总结 ---")
    print("防止重复消费的关键点：")
    print("1. ✅ 消息唯一ID：确保每条消息有唯一标识")
    print("2. ✅ 已处理记录：使用 Set/Hash 记录已处理的消息ID")
    print("3. ✅ 原子操作：使用 BRPOPLPUSH 保证原子性")
    print("4. ✅ 幂等性设计：确保操作可重复执行而不影响结果")
    print("5. ✅ 消息确认：处理完成后明确确认")
    print("6. ✅ 故障恢复：定期检查处理队列，恢复超时消息")
    
    # 清理
    r.delete('reliable_queue', 'reliable_queue:processing', 'reliable_queue:processed')
    r.delete('reliable_queue2', 'reliable_queue2:processing', 'reliable_queue2:processed')
    r.delete('processed:operations')
    
    return True

def exercise_12_redis_streams_consumer_group():
    """练习12: Redis Streams Consumer Group 深入实践"""
    print_section("练习12: Redis Streams Consumer Group 深入实践")
    
    print("""
Redis Streams 是 Redis 5.0+ 引入的强大消息队列功能，相比 List 类型具有以下优势：

1. Consumer Groups（消费者组）
   - 多个消费者实例可以组成一个消费者组
   - 每条消息只会被组内的一个消费者处理
   - 支持负载均衡和故障转移

2. 消息确认机制 (ACK)
   - 消费者处理完消息后需要明确确认
   - 未确认的消息会进入 Pending 状态
   - 支持故障恢复和重试

3. 消息持久化
   - 消息自动持久化到 Redis
   - 支持消息ID追踪
   - 支持消息范围查询

4. 自动消息ID
   - 支持时间戳-序号格式的ID
   - 保证消息顺序和唯一性
    """)
    
    class StreamConsumerGroup:
        """Redis Streams Consumer Group 实现"""
        
        def __init__(self, stream_name, group_name, redis_client):
            self.stream_name = stream_name
            self.group_name = group_name
            self.r = redis_client
            self._ensure_group_exists()
        
        def _ensure_group_exists(self):
            """确保消费者组存在，如果不存在则创建"""
            try:
                # 尝试创建消费者组，从消息ID 0 开始（$ 表示最新消息）
                self.r.xgroup_create(
                    name=self.stream_name,
                    groupname=self.group_name,
                    id='0',  # 从流的开头开始，或使用 '$' 表示只处理新消息
                    mkstream=True  # 如果流不存在则创建
                )
                print(f"✅ 创建消费者组: {self.group_name}")
            except redis.exceptions.ResponseError as e:
                if "BUSYGROUP" in str(e):
                    print(f"ℹ️  消费者组 {self.group_name} 已存在")
                else:
                    raise
        
        def produce(self, message_data, message_id='*'):
            """生产消息到 Stream
            message_id='*' 表示让 Redis 自动生成ID
            """
            message_id = self.r.xadd(self.stream_name, message_data, id=message_id)
            print(f"📤 生产消息 ID: {message_id}, 内容: {message_data}")
            return message_id
        
        def consume(self, consumer_name, count=1, block=1000):
            """消费者从组内读取消息
            - consumer_name: 消费者名称（通常是服务实例ID）
            - count: 每次读取的消息数量
            - block: 阻塞等待时间（毫秒），0 表示不阻塞
            """
            try:
                # XREADGROUP: 从消费者组读取消息
                # > 表示只读取未分配给其他消费者的新消息
                messages = self.r.xreadgroup(
                    groupname=self.group_name,
                    consumername=consumer_name,
                    streams={self.stream_name: '>'},  # '>' 表示只读取新消息
                    count=count,
                    block=block
                )
                
                if messages:
                    stream, message_list = messages[0]
                    result = []
                    for msg_id, msg_data in message_list:
                        result.append({
                            'id': msg_id,
                            'data': msg_data
                        })
                        print(f"📥 [{consumer_name}] 消费消息 ID: {msg_id}, 内容: {msg_data}")
                    return result
                return []
            except Exception as e:
                print(f"❌ 消费消息失败: {e}")
                return []
        
        def ack(self, *message_ids):
            """确认消息已处理完成"""
            if message_ids:
                acked_count = self.r.xack(self.stream_name, self.group_name, *message_ids)
                print(f"✅ 确认消息: {message_ids}, 已确认数量: {acked_count}")
                return acked_count
            return 0
        
        def get_pending_messages(self, consumer_name=None, count=10):
            """获取待处理的消息（Pending List）
            - consumer_name: 如果指定，只返回该消费者的待处理消息
            """
            if consumer_name:
                pending = self.r.xpending_range(
                    name=self.stream_name,
                    groupname=self.group_name,
                    min='-',
                    max='+',
                    count=count,
                    consumername=consumer_name
                )
            else:
                pending = self.r.xpending(
                    name=self.stream_name,
                    groupname=self.group_name
                )
            return pending
        
        def claim_pending_messages(self, consumer_name, min_idle_time=60000, count=10):
            """认领其他消费者超时的待处理消息
            - min_idle_time: 最小空闲时间（毫秒），超过此时间的消息可以被认领
            """
            try:
                # XPENDING + XCLAIM: 获取并认领超时的消息
                pending = self.r.xpending_range(
                    name=self.stream_name,
                    groupname=self.group_name,
                    min='-',
                    max='+',
                    count=count
                )
                
                if not pending:
                    return []
                
                # 获取超时的消息ID
                message_ids = [
                    msg['message_id'] 
                    for msg in pending 
                    if msg['time_since_delivered'] >= min_idle_time
                ]
                
                if message_ids:
                    # 认领这些消息
                    claimed = self.r.xclaim(
                        name=self.stream_name,
                        groupname=self.group_name,
                        consumername=consumer_name,
                        min_idle_time=min_idle_time,
                        message_ids=message_ids
                    )
                    print(f"🔄 [{consumer_name}] 认领了 {len(claimed)} 条超时消息")
                    return claimed
                return []
            except Exception as e:
                print(f"❌ 认领消息失败: {e}")
                return []
        
        def get_group_info(self):
            """获取消费者组信息"""
            try:
                info = self.r.xinfo_groups(self.stream_name)
                for group in info:
                    if group['name'] == self.group_name:
                        return group
                return None
            except Exception as e:
                print(f"❌ 获取组信息失败: {e}")
                return None
        
        def get_consumers_info(self):
            """获取消费者组内的消费者信息"""
            try:
                consumers = self.r.xinfo_consumers(self.stream_name, self.group_name)
                return consumers
            except Exception as e:
                print(f"❌ 获取消费者信息失败: {e}")
                return []
        
        def get_stream_info(self):
            """获取 Stream 信息"""
            try:
                info = self.r.xinfo_stream(self.stream_name)
                return info
            except Exception as e:
                print(f"❌ 获取流信息失败: {e}")
                return None
    
    # ========== 场景1: 基本使用 - 多个消费者共享同一个组 ==========
    print("\n" + "="*60)
    print("场景1: 多个消费者实例共享同一个 Consumer Group")
    print("="*60)
    
    stream_queue = StreamConsumerGroup('orders_stream', 'order_processors', r)
    
    # 生产者发送消息
    print("\n--- 生产者发送消息 ---")
    for i in range(6):
        stream_queue.produce({
            'order_id': f'ORD_{1000+i}',
            'amount': 100 + i * 10,
            'customer': f'customer_{i+1}'
        })
        time.sleep(0.1)
    
    # 模拟多个服务实例（消费者）
    print("\n--- 多个消费者实例消费消息 ---")
    print("说明: 每个消费者实例从同一个组读取，每条消息只会被一个实例处理")
    
    def consumer_instance(instance_id, message_count=2):
        """模拟一个消费者实例"""
        print(f"\n[消费者实例 {instance_id}] 开始消费...")
        messages = stream_queue.consume(f'consumer_{instance_id}', count=message_count, block=0)
        for msg in messages:
            print(f"  [{instance_id}] 处理消息: {msg['data']}")
            time.sleep(0.2)  # 模拟处理时间
            # 确认消息已处理
            stream_queue.ack(msg['id'])
        return messages
    
    # 三个消费者实例同时消费
    consumer1_msgs = consumer_instance('instance_1', 2)
    consumer2_msgs = consumer_instance('instance_2', 2)
    consumer3_msgs = consumer_instance('instance_3', 2)
    
    print(f"\n✅ 消费者1处理了 {len(consumer1_msgs)} 条消息")
    print(f"✅ 消费者2处理了 {len(consumer2_msgs)} 条消息")
    print(f"✅ 消费者3处理了 {len(consumer3_msgs)} 条消息")
    print("✅ 总共6条消息被3个消费者分担处理，没有重复消费")
    
    # ========== 场景2: 消息确认机制 ==========
    print("\n" + "="*60)
    print("场景2: 消息确认机制 (ACK)")
    print("="*60)
    
    stream_queue2 = StreamConsumerGroup('tasks_stream', 'task_workers', r)
    
    # 发送任务
    print("\n--- 发送任务 ---")
    task_ids = []
    for i in range(3):
        msg_id = stream_queue2.produce({
            'task_type': 'process_data',
            'task_id': f'TASK_{i+1}',
            'priority': 'high'
        })
        task_ids.append(msg_id)
        time.sleep(0.1)
    
    # 消费者读取消息（但不确认）
    print("\n--- 消费者读取消息（模拟处理中）---")
    messages = stream_queue2.consume('worker_1', count=3, block=0)
    
    # 查看待处理消息
    print("\n--- 查看待处理消息 (Pending) ---")
    pending = stream_queue2.get_pending_messages()
    if isinstance(pending, dict):
        print(f"待处理消息总数: {pending.get('pending', 0)}")
    else:
        print(f"待处理消息: {len(pending)} 条")
        for msg in pending[:3]:
            print(f"  - 消息ID: {msg.get('message_id')}, 消费者: {msg.get('consumer')}, "
                  f"空闲时间: {msg.get('time_since_delivered')}ms")
    
    # 确认部分消息
    print("\n--- 确认前2条消息已处理 ---")
    if len(messages) >= 2:
        stream_queue2.ack(messages[0]['id'], messages[1]['id'])
    
    # 再次查看待处理消息
    pending_after = stream_queue2.get_pending_messages()
    if isinstance(pending_after, dict):
        print(f"剩余待处理消息: {pending_after.get('pending', 0)}")
    else:
        print(f"剩余待处理消息: {len(pending_after)} 条")
    
    # 确认最后一条消息
    if len(messages) >= 3:
        stream_queue2.ack(messages[2]['id'])
    
    # ========== 场景3: 故障恢复 - 认领超时消息 ==========
    print("\n" + "="*60)
    print("场景3: 故障恢复 - 认领超时消息")
    print("="*60)
    
    stream_queue3 = StreamConsumerGroup('critical_tasks', 'task_group', r)
    
    # 发送关键任务
    print("\n--- 发送关键任务 ---")
    for i in range(3):
        stream_queue3.produce({
            'task': f'critical_task_{i+1}',
            'deadline': time.time() + 60
        })
        time.sleep(0.1)
    
    # 消费者1读取消息但崩溃（不确认）
    print("\n--- 消费者1读取消息后崩溃（未确认）---")
    crashed_msgs = stream_queue3.consume('worker_crashed', count=3, block=0)
    print(f"消费者1读取了 {len(crashed_msgs)} 条消息，但崩溃了（未确认）")
    
    # 查看待处理消息
    print("\n--- 查看待处理消息 ---")
    pending = stream_queue3.get_pending_messages('worker_crashed')
    print(f"worker_crashed 的待处理消息: {len(pending)} 条")
    
    # 另一个消费者认领超时消息（模拟故障恢复）
    print("\n--- 消费者2认领超时消息（故障恢复）---")
    # 注意：这里设置 min_idle_time=100 毫秒，实际生产环境应该设置更长（如60秒）
    claimed = stream_queue3.claim_pending_messages('worker_recovery', min_idle_time=100, count=10)
    
    if claimed:
        print(f"消费者2成功认领了 {len(claimed)} 条消息")
        for msg in claimed:
            msg_id, msg_data = msg
            print(f"  - 处理认领的消息: {msg_id} - {msg_data}")
            # 处理并确认
            stream_queue3.ack(msg_id)
    
    # ========== 场景4: 消费者组信息查询 ==========
    print("\n" + "="*60)
    print("场景4: 消费者组信息查询")
    print("="*60)
    
    # 获取消费者组信息
    group_info = stream_queue3.get_group_info()
    if group_info:
        print("\n--- 消费者组信息 ---")
        print(f"组名: {group_info['name']}")
        print(f"消费者数量: {group_info['consumers']}")
        print(f"待处理消息数: {group_info['pending']}")
        print(f"最后交付的ID: {group_info['last-delivered-id']}")
    
    # 获取消费者信息
    consumers_info = stream_queue3.get_consumers_info()
    if consumers_info:
        print("\n--- 消费者信息 ---")
        for consumer in consumers_info:
            print(f"消费者: {consumer['name']}")
            print(f"  待处理消息: {consumer['pending']}")
            print(f"  空闲时间: {consumer['idle']}ms")
    
    # 获取 Stream 信息
    stream_info = stream_queue3.get_stream_info()
    if stream_info:
        print("\n--- Stream 信息 ---")
        print(f"消息总数: {stream_info['length']}")
        print(f"最后一条消息ID: {stream_info['last-entry'][0] if stream_info.get('last-entry') else 'N/A'}")
    
    # ========== 场景5: 多实例负载均衡演示 ==========
    print("\n" + "="*60)
    print("场景5: 多实例负载均衡演示")
    print("="*60)
    
    stream_queue4 = StreamConsumerGroup('load_balance_stream', 'lb_group', r)
    
    # 发送大量消息
    print("\n--- 发送20条消息 ---")
    for i in range(20):
        stream_queue4.produce({
            'job_id': f'JOB_{i+1}',
            'data': f'data_{i+1}'
        })
    
    # 模拟4个服务实例同时消费
    print("\n--- 4个服务实例同时消费（负载均衡）---")
    
    def worker_thread(worker_id):
        """工作线程，模拟一个服务实例"""
        processed = 0
        while True:
            messages = stream_queue4.consume(f'worker_{worker_id}', count=5, block=100)
            if not messages:
                break
            for msg in messages:
                # 模拟处理
                time.sleep(0.05)
                stream_queue4.ack(msg['id'])
                processed += 1
            if processed >= 5:  # 每个worker处理5条消息
                break
        print(f"  [Worker {worker_id}] 处理了 {processed} 条消息")
        return processed
    
    # 启动4个worker线程
    threads = []
    results = {}
    for i in range(1, 5):
        t = threading.Thread(target=lambda wid=i: results.update({wid: worker_thread(wid)}))
        threads.append(t)
        t.start()
    
    # 等待所有线程完成
    for t in threads:
        t.join()
    
    total_processed = sum(results.values())
    print(f"\n✅ 总共处理了 {total_processed} 条消息")
    print(f"✅ 负载分布: {results}")
    print("✅ 每条消息只被一个worker处理，实现了负载均衡")
    
    # ========== 总结 ==========
    print("\n" + "="*60)
    print("Redis Streams Consumer Group 核心要点总结")
    print("="*60)
    print("""
1. ✅ 消费者组机制
   - 多个消费者实例可以加入同一个消费者组
   - 每条消息只会被组内的一个消费者处理
   - 实现负载均衡和故障转移

2. ✅ 消息确认机制 (ACK)
   - 消费者处理完消息后必须调用 XACK 确认
   - 未确认的消息会进入 Pending 状态
   - 可以通过 XPENDING 查看待处理消息

3. ✅ 故障恢复
   - 使用 XCLAIM 认领其他消费者超时的消息
   - 设置合理的 min_idle_time 避免过早认领
   - 定期检查 Pending 消息并处理

4. ✅ 消息ID管理
   - Redis 自动生成消息ID（时间戳-序号格式）
   - 支持自定义消息ID
   - 使用 '>' 读取新消息，使用消息ID读取历史消息

5. ✅ 生产环境最佳实践
   - 为每个服务实例使用唯一的消费者名称
   - 设置合理的消息确认超时时间
   - 实现消息处理的重试机制
   - 监控消费者组的健康状态
   - 定期清理已确认的消息（XDEL 或 XTRIM）

6. ✅ 与 List 类型的对比
   - Streams 更适合需要消息确认和故障恢复的场景
   - Streams 支持消费者组，List 需要手动实现
   - Streams 提供更好的消息追踪和监控能力
   - Streams 支持消息范围查询和历史消息读取
    """)
    
    # 清理
    print("\n🧹 清理测试数据...")
    r.delete('orders_stream', 'tasks_stream', 'critical_tasks', 'load_balance_stream')
    print("✅ 清理完成")
    
    return True

def exercise_13_consumer_group_mechanism_deep_dive():
    """练习13: Consumer Group 机制深度解析"""
    print_section("练习13: Consumer Group 机制深度解析")
    
    print("""
════════════════════════════════════════════════════════════════
Consumer Group 核心机制深度解析
════════════════════════════════════════════════════════════════

一、Consumer Group 的工作原理
────────────────────────────────────────────────────────────

1. 消息分发机制（如何确保每条消息只被一个消费者处理）

   Stream 消息队列
   ┌─────────────────────────────────────┐
   │  msg1  msg2  msg3  msg4  msg5  ... │
   └─────────────────────────────────────┘
              │
              │ XREADGROUP
              ▼
   ┌─────────────────────────────────────┐
   │      Consumer Group: "workers"      │
   │  ┌──────────────────────────────┐  │
   │  │  Pending List (待处理列表)   │  │
   │  │  - msg1 → consumer_1         │  │
   │  │  - msg2 → consumer_2         │  │
   │  │  - msg3 → consumer_1         │  │
   │  └──────────────────────────────┘  │
   └─────────────────────────────────────┘
              │
        ┌─────┴─────┬─────────┐
        ▼           ▼         ▼
   consumer_1  consumer_2  consumer_3
   (实例1)     (实例2)     (实例3)

   关键机制：
   - 当消费者调用 XREADGROUP 时，消息被"分配"给该消费者
   - 消息进入 Pending List，记录分配给哪个消费者
   - 其他消费者无法读取已分配给其他消费者的消息
   - 只有通过 XACK 确认后，消息才会从 Pending List 移除

2. Pending List 的内部结构

   Pending List 存储了所有已分配但未确认的消息：
   
   ┌─────────────────────────────────────────────┐
   │ Message ID | Consumer | Delivery Time | Count│
   ├─────────────────────────────────────────────┤
   │ 1234567890-0 | consumer_1 | 1000ms | 1     │
   │ 1234567891-0 | consumer_2 | 1500ms | 1     │
   │ 1234567892-0 | consumer_1 | 2000ms | 2     │
   └─────────────────────────────────────────────┘
   
   字段说明：
   - Message ID: 消息的唯一标识
   - Consumer: 分配给哪个消费者
   - Delivery Time: 消息被分配的时间（毫秒）
   - Count: 消息被尝试读取的次数

3. 消息确认机制 (ACK)

   流程：
   1. 消费者读取消息 → 消息进入 Pending List
   2. 消费者处理消息
   3. 消费者调用 XACK → 消息从 Pending List 移除
   4. 如果消费者崩溃，消息保留在 Pending List 中
   5. 其他消费者可以通过 XCLAIM 认领超时消息

4. 故障恢复机制

   场景：consumer_1 崩溃，消息未确认
   
   步骤：
   1. consumer_2 定期检查 Pending List
   2. 发现 consumer_1 的消息超过 min_idle_time
   3. consumer_2 调用 XCLAIM 认领这些消息
   4. 消息重新分配给 consumer_2
   5. consumer_2 处理并确认消息

二、关键命令详解
────────────────────────────────────────────────────────────

1. XGROUP CREATE - 创建消费者组
   XGROUP CREATE stream_name group_name id [MKSTREAM]
   
   - id='0': 从流的开头开始读取所有消息
   - id='$': 只读取创建组之后的新消息
   - MKSTREAM: 如果流不存在则创建

2. XREADGROUP - 从消费者组读取消息
   XREADGROUP GROUP group_name consumer_name [COUNT count] [BLOCK ms] STREAMS stream_name [>|id]
   
   - '>': 只读取未分配给其他消费者的新消息
   - id: 读取指定ID之后的消息（包括历史消息）
   - COUNT: 每次读取的消息数量
   - BLOCK: 阻塞等待时间（毫秒）

3. XACK - 确认消息已处理
   XACK stream_name group_name message_id [message_id ...]
   
   - 从 Pending List 中移除消息
   - 返回成功确认的消息数量

4. XPENDING - 查看待处理消息
   XPENDING stream_name group_name [start] [end] [count] [consumer_name]
   
   - 返回 Pending List 的统计信息
   - 可以查看特定消费者的待处理消息

5. XCLAIM - 认领超时消息
   XCLAIM stream_name group_name consumer_name min_idle_time message_id [message_id ...]
   
   - 将超时的消息重新分配给新的消费者
   - min_idle_time: 最小空闲时间（毫秒）

6. XINFO - 查看消费者组信息
   XINFO GROUPS stream_name
   XINFO CONSUMERS stream_name group_name
   XINFO STREAM stream_name
    """)
    
    class AdvancedConsumerGroup:
        """高级 Consumer Group 实现，展示内部机制"""
        
        def __init__(self, stream_name, group_name, redis_client):
            self.stream_name = stream_name
            self.group_name = group_name
            self.r = redis_client
        
        def create_group(self, start_id='0', mkstream=True):
            """创建消费者组，展示不同起始ID的影响"""
            try:
                self.r.xgroup_create(
                    name=self.stream_name,
                    groupname=self.group_name,
                    id=start_id,
                    mkstream=mkstream
                )
                print(f"✅ 创建消费者组: {self.group_name}, 起始ID: {start_id}")
                return True
            except redis.exceptions.ResponseError as e:
                if "BUSYGROUP" in str(e):
                    print(f"ℹ️  消费者组 {self.group_name} 已存在")
                    return False
                raise
        
        def produce_with_tracking(self, message_data):
            """生产消息并返回消息ID"""
            message_id = self.r.xadd(self.stream_name, message_data)
            print(f"📤 生产消息 ID: {message_id}, 内容: {message_data}")
            return message_id
        
        def consume_with_mechanism_demo(self, consumer_name, count=1, block=1000):
            """消费消息，详细展示内部机制"""
            print(f"\n[机制演示] {consumer_name} 调用 XREADGROUP...")
            
            # 读取前查看 Pending List
            pending_before = self.r.xpending(self.stream_name, self.group_name)
            print(f"  [机制] 读取前 Pending List 状态: {pending_before}")
            
            # 读取消息
            messages = self.r.xreadgroup(
                groupname=self.group_name,
                consumername=consumer_name,
                streams={self.stream_name: '>'},
                count=count,
                block=block
            )
            
            if messages:
                stream, message_list = messages[0]
                print(f"  [机制] 成功读取 {len(message_list)} 条消息")
                
                # 读取后查看 Pending List
                pending_after = self.r.xpending(self.stream_name, self.group_name)
                print(f"  [机制] 读取后 Pending List 状态: {pending_after}")
                
                result = []
                for msg_id, msg_data in message_list:
                    # 查看这条消息在 Pending List 中的详细信息
                    pending_detail = self.r.xpending_range(
                        name=self.stream_name,
                        groupname=self.group_name,
                        min=msg_id,
                        max=msg_id,
                        count=1
                    )
                    if pending_detail:
                        detail = pending_detail[0]
                        print(f"  [机制] 消息 {msg_id} 已分配给 {detail['consumer']}, "
                              f"空闲时间: {detail['time_since_delivered']}ms, "
                              f"读取次数: {detail['times_delivered']}")
                    
                    result.append({
                        'id': msg_id,
                        'data': msg_data,
                        'consumer': consumer_name
                    })
                return result
            else:
                print(f"  [机制] 未读取到消息")
                return []
        
        def ack_with_mechanism_demo(self, *message_ids):
            """确认消息，展示确认机制"""
            if not message_ids:
                return 0
            
            print(f"\n[机制演示] 确认消息: {message_ids}")
            
            # 确认前查看 Pending List
            pending_before = self.r.xpending(self.stream_name, self.group_name)
            print(f"  [机制] 确认前 Pending List: {pending_before}")
            
            # 确认消息
            acked_count = self.r.xack(self.stream_name, self.group_name, *message_ids)
            
            # 确认后查看 Pending List
            pending_after = self.r.xpending(self.stream_name, self.group_name)
            print(f"  [机制] 确认后 Pending List: {pending_after}")
            print(f"  [机制] 成功确认 {acked_count} 条消息，已从 Pending List 移除")
            
            return acked_count
        
        def demonstrate_pending_list(self):
            """详细展示 Pending List 的结构和内容"""
            print("\n" + "="*60)
            print("Pending List 详细结构展示")
            print("="*60)
            
            # 获取 Pending List 摘要
            pending_summary = self.r.xpending(self.stream_name, self.group_name)
            print(f"\n📊 Pending List 摘要:")
            if isinstance(pending_summary, dict):
                print(f"  总待处理消息数: {pending_summary.get('pending', 0)}")
                print(f"  最小消息ID: {pending_summary.get('min', 'N/A')}")
                print(f"  最大消息ID: {pending_summary.get('max', 'N/A')}")
                print(f"  消费者列表: {pending_summary.get('consumers', [])}")
            else:
                print(f"  待处理消息数: {pending_summary}")
            
            # 获取详细的 Pending 消息列表
            pending_messages = self.r.xpending_range(
                name=self.stream_name,
                groupname=self.group_name,
                min='-',
                max='+',
                count=100
            )
            
            if pending_messages:
                print(f"\n📋 详细 Pending 消息列表 ({len(pending_messages)} 条):")
                print(f"{'消息ID':<20} {'消费者':<15} {'空闲时间(ms)':<15} {'读取次数':<10}")
                print("-" * 60)
                for msg in pending_messages:
                    print(f"{msg['message_id']:<20} {msg['consumer']:<15} "
                          f"{msg['time_since_delivered']:<15} {msg['times_delivered']:<10}")
            else:
                print("\n✅ Pending List 为空，所有消息都已确认")
        
        def demonstrate_claim_mechanism(self, new_consumer, min_idle_time=100):
            """详细展示消息认领机制"""
            print("\n" + "="*60)
            print("消息认领机制演示")
            print("="*60)
            
            # 获取所有待处理消息
            all_pending = self.r.xpending_range(
                name=self.stream_name,
                groupname=self.group_name,
                min='-',
                max='+',
                count=100
            )
            
            if not all_pending:
                print("ℹ️  没有待处理的消息")
                return []
            
            # 筛选超时的消息
            timed_out_messages = [
                msg for msg in all_pending
                if msg['time_since_delivered'] >= min_idle_time
            ]
            
            print(f"\n📊 待处理消息统计:")
            print(f"  总待处理: {len(all_pending)} 条")
            print(f"  超时消息 (>{min_idle_time}ms): {len(timed_out_messages)} 条")
            
            if timed_out_messages:
                print(f"\n🔄 [{new_consumer}] 开始认领超时消息...")
                print(f"  认领条件: 空闲时间 >= {min_idle_time}ms")
                
                # 按消费者分组显示
                by_consumer = {}
                for msg in timed_out_messages:
                    consumer = msg['consumer']
                    if consumer not in by_consumer:
                        by_consumer[consumer] = []
                    by_consumer[consumer].append(msg)
                
                print(f"\n  超时消息分布:")
                for consumer, msgs in by_consumer.items():
                    print(f"    {consumer}: {len(msgs)} 条消息")
                
                # 认领消息
                message_ids = [msg['message_id'] for msg in timed_out_messages]
                claimed = self.r.xclaim(
                    name=self.stream_name,
                    groupname=self.group_name,
                    consumername=new_consumer,
                    min_idle_time=min_idle_time,
                    message_ids=message_ids
                )
                
                print(f"\n✅ 成功认领 {len(claimed)} 条消息")
                print(f"  认领前 Pending List: {len(all_pending)} 条")
                
                pending_after = self.r.xpending_range(
                    name=self.stream_name,
                    groupname=self.group_name,
                    min='-',
                    max='+',
                    count=100
                )
                print(f"  认领后 Pending List: {len(pending_after)} 条")
                print(f"  (认领后消息仍在 Pending List，但已重新分配给 {new_consumer})")
                
                return claimed
            else:
                print("ℹ️  没有超时的消息需要认领")
                return []
        
        def demonstrate_consumer_balance(self):
            """演示消费者负载均衡机制"""
            print("\n" + "="*60)
            print("消费者负载均衡机制演示")
            print("="*60)
            
            # 获取所有消费者信息
            consumers = self.r.xinfo_consumers(self.stream_name, self.group_name)
            
            if not consumers:
                print("ℹ️  当前没有活跃的消费者")
                return
            
            print(f"\n📊 消费者负载分布:")
            print(f"{'消费者名称':<20} {'待处理消息数':<15} {'空闲时间(ms)':<15}")
            print("-" * 50)
            
            total_pending = 0
            for consumer in consumers:
                pending_count = consumer.get('pending', 0)
                idle_time = consumer.get('idle', 0)
                total_pending += pending_count
                print(f"{consumer['name']:<20} {pending_count:<15} {idle_time:<15}")
            
            print(f"\n📈 负载均衡分析:")
            if consumers:
                avg_pending = total_pending / len(consumers) if consumers else 0
                print(f"  平均每个消费者待处理: {avg_pending:.2f} 条")
                
                # 计算负载差异
                pending_counts = [c.get('pending', 0) for c in consumers]
                if pending_counts:
                    max_pending = max(pending_counts)
                    min_pending = min(pending_counts)
                    imbalance = max_pending - min_pending
                    print(f"  最大负载差异: {imbalance} 条")
                    
                    if imbalance == 0:
                        print("  ✅ 负载完全均衡")
                    elif imbalance <= 2:
                        print("  ✅ 负载基本均衡")
                    else:
                        print(f"  ⚠️  负载不均衡，建议检查消费者处理速度")
        
        def get_detailed_group_info(self):
            """获取详细的消费者组信息"""
            print("\n" + "="*60)
            print("消费者组详细信息")
            print("="*60)
            
            # 组信息
            groups = self.r.xinfo_groups(self.stream_name)
            group_info = None
            for g in groups:
                if g['name'] == self.group_name:
                    group_info = g
                    break
            
            if group_info:
                print(f"\n📊 组信息:")
                print(f"  组名: {group_info['name']}")
                print(f"  消费者数量: {group_info['consumers']}")
                print(f"  待处理消息数: {group_info['pending']}")
                print(f"  最后交付的消息ID: {group_info['last-delivered-id']}")
            
            # Stream 信息
            stream_info = self.r.xinfo_stream(self.stream_name)
            if stream_info:
                print(f"\n📊 Stream 信息:")
                print(f"  消息总数: {stream_info['length']}")
                print(f"  第一个消息ID: {stream_info.get('first-entry', ['N/A'])[0] if stream_info.get('first-entry') else 'N/A'}")
                print(f"  最后一个消息ID: {stream_info.get('last-entry', ['N/A'])[0] if stream_info.get('last-entry') else 'N/A'}")
    
    # ========== 场景1: 深入演示消息分发机制 ==========
    print("\n" + "="*70)
    print("场景1: 消息分发机制深度演示")
    print("="*70)
    
    cg1 = AdvancedConsumerGroup('mechanism_demo', 'demo_group', r)
    cg1.create_group('0', mkstream=True)
    
    # 生产消息
    print("\n--- 步骤1: 生产消息 ---")
    for i in range(6):
        cg1.produce_with_tracking({
            'task_id': f'TASK_{i+1}',
            'priority': 'high' if i % 2 == 0 else 'normal'
        })
        time.sleep(0.1)
    
    # 三个消费者读取消息，展示分发机制
    print("\n--- 步骤2: 三个消费者读取消息（展示分发机制）---")
    consumer1_msgs = cg1.consume_with_mechanism_demo('worker_1', count=2, block=0)
    consumer2_msgs = cg1.consume_with_mechanism_demo('worker_2', count=2, block=0)
    consumer3_msgs = cg1.consume_with_mechanism_demo('worker_3', count=2, block=0)
    
    # 展示 Pending List
    cg1.demonstrate_pending_list()
    
    # 展示负载均衡
    cg1.demonstrate_consumer_balance()
    
    # 确认消息
    print("\n--- 步骤3: 确认消息（展示确认机制）---")
    if consumer1_msgs:
        cg1.ack_with_mechanism_demo(*[msg['id'] for msg in consumer1_msgs])
    if consumer2_msgs:
        cg1.ack_with_mechanism_demo(*[msg['id'] for msg in consumer2_msgs])
    
    # 再次查看 Pending List
    print("\n--- 步骤4: 确认后的 Pending List ---")
    cg1.demonstrate_pending_list()
    
    # ========== 场景2: 故障恢复机制深度演示 ==========
    print("\n" + "="*70)
    print("场景2: 故障恢复机制深度演示")
    print("="*70)
    
    cg2 = AdvancedConsumerGroup('recovery_demo', 'recovery_group', r)
    cg2.create_group('0', mkstream=True)
    
    # 生产消息
    print("\n--- 步骤1: 生产关键任务 ---")
    for i in range(4):
        cg2.produce_with_tracking({
            'critical_task': f'CT_{i+1}',
            'deadline': time.time() + 60
        })
        time.sleep(0.1)
    
    # 消费者1读取消息但崩溃（不确认）
    print("\n--- 步骤2: 消费者1读取消息后崩溃（未确认）---")
    crashed_msgs = cg2.consume_with_mechanism_demo('worker_crashed', count=4, block=0)
    print(f"  ⚠️  消费者1读取了 {len(crashed_msgs)} 条消息，但崩溃了")
    
    # 等待一段时间，模拟消息超时
    print("\n--- 步骤3: 等待消息超时（模拟）---")
    time.sleep(0.2)  # 实际生产环境应该是分钟级别
    
    # 展示 Pending List
    cg2.demonstrate_pending_list()
    
    # 消费者2认领超时消息
    print("\n--- 步骤4: 消费者2认领超时消息（故障恢复）---")
    claimed = cg2.demonstrate_claim_mechanism('worker_recovery', min_idle_time=100)
    
    if claimed:
        # 处理并确认认领的消息
        print("\n--- 步骤5: 处理并确认认领的消息 ---")
        for msg_id, msg_data in claimed:
            print(f"  处理消息: {msg_id} - {msg_data}")
            cg2.ack_with_mechanism_demo(msg_id)
    
    # 最终状态
    print("\n--- 最终状态 ---")
    cg2.demonstrate_pending_list()
    cg2.get_detailed_group_info()
    
    # ========== 场景3: 消费者组状态监控 ==========
    print("\n" + "="*70)
    print("场景3: 消费者组状态监控")
    print("="*70)
    
    cg3 = AdvancedConsumerGroup('monitor_demo', 'monitor_group', r)
    cg3.create_group('0', mkstream=True)
    
    # 生产消息
    for i in range(10):
        cg3.produce_with_tracking({'job': f'JOB_{i+1}'})
    
    # 多个消费者消费
    workers = ['worker_a', 'worker_b', 'worker_c']
    for worker in workers:
        msgs = cg3.consume_with_mechanism_demo(worker, count=3, block=0)
        if msgs:
            # 只确认部分消息，模拟不同处理速度
            if worker == 'worker_a':
                cg3.ack_with_mechanism_demo(*[msg['id'] for msg in msgs[:2]])  # 确认2条
            elif worker == 'worker_b':
                cg3.ack_with_mechanism_demo(*[msg['id'] for msg in msgs])  # 全部确认
            # worker_c 不确认，模拟处理慢
    
    # 展示完整状态
    cg3.demonstrate_pending_list()
    cg3.demonstrate_consumer_balance()
    cg3.get_detailed_group_info()
    
    # ========== 总结 ==========
    print("\n" + "="*70)
    print("Consumer Group 机制核心要点总结")
    print("="*70)
    print("""
1. ✅ 消息分发机制
   - XREADGROUP 是原子操作，确保消息只被一个消费者读取
   - 消息读取后立即进入 Pending List，记录分配给哪个消费者
   - 使用 '>' 只读取新消息，使用消息ID可以读取历史消息

2. ✅ Pending List 的作用
   - 存储所有已分配但未确认的消息
   - 记录消息分配给哪个消费者
   - 记录消息被分配的时间（用于超时判断）
   - 记录消息被读取的次数（用于重试计数）

3. ✅ 消息确认机制 (XACK)
   - 必须显式调用 XACK 确认消息已处理
   - 确认后消息从 Pending List 移除
   - 未确认的消息会一直保留在 Pending List 中

4. ✅ 故障恢复机制 (XCLAIM)
   - 通过 XPENDING 查看待处理消息
   - 通过 XCLAIM 认领超时的消息
   - min_idle_time 参数控制何时可以认领（避免过早认领）
   - 认领后消息重新分配给新消费者，但仍在 Pending List 中

5. ✅ 负载均衡机制
   - Redis 自动将消息分配给不同的消费者
   - 每个消费者独立读取，互不干扰
   - 可以通过 XINFO CONSUMERS 监控每个消费者的负载

6. ✅ 最佳实践
   - 为每个服务实例使用唯一的消费者名称（如：服务名_实例ID）
   - 设置合理的消息处理超时时间
   - 定期检查 Pending List，处理超时消息
   - 监控消费者组的健康状态
   - 实现消息处理的重试机制
   - 考虑使用 XTRIM 定期清理旧消息（如果不需要历史消息）

7. ✅ 与其他消息队列的对比
   - Kafka: Consumer Group 概念类似，但 Redis Streams 更轻量
   - RabbitMQ: Redis Streams 没有复杂的路由规则，但更简单
   - Redis List: Streams 提供更好的消息追踪和故障恢复能力
    """)
    
    # 清理
    print("\n🧹 清理测试数据...")
    r.delete('mechanism_demo', 'recovery_demo', 'monitor_demo')
    print("✅ 清理完成")
    
    return True

def main():
    """主函数"""
    print("\n" + "🚀 " * 20)
    print("List 类型深入实践")
    print("Day 4: 学习 List 类型的所有操作和应用场景")
    print("🚀 " * 20)
    
    exercises = [
        exercise_1_list_basic,
        exercise_2_list_range,
        exercise_3_list_modify,
        exercise_4_list_blocking,
        exercise_5_message_queue,
        exercise_6_recent_messages,
        exercise_7_article_list,
        exercise_8_stack_and_queue,
        exercise_9_list_operations,
        exercise_10_practical_example,
        exercise_11_prevent_duplicate_consumption,
        exercise_12_redis_streams_consumer_group,
        exercise_13_consumer_group_mechanism_deep_dive,
    ]
    
    results = []
    for exercise in exercises:
        try:
            result = exercise()
            results.append(result)
        except Exception as e:
            print(f"❌ 练习执行失败: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    # 总结
    print_section("练习总结")
    passed = sum(results)
    total = len(results)
    print(f"✅ 通过: {passed}/{total}")
    
    if passed == total:
        print("🎉 恭喜！List 类型练习完成！")
        print("📝 你学会了:")
        print("   - List 基本操作（LPUSH, RPUSH, LPOP, RPOP）")
        print("   - List 范围操作（LRANGE, LINDEX）")
        print("   - List 修改操作（LSET, LINSERT, LREM, LTRIM）")
        print("   - List 阻塞操作（BLPOP, BRPOP）")
        print("   - 消息队列实现")
        print("   - 最新消息列表")
        print("   - 文章列表分页")
        print("   - 栈和队列的实现")
        print("   - 任务队列系统")
        print("   - 防止消息重复消费")
        print("   - Redis Streams Consumer Group 深入实践")
        print("   - Consumer Group 机制深度解析")
        print("\n📝 下一步: 学习 Set 和 Sorted Set 类型")
    else:
        print("⚠️  部分练习未通过，请检查代码")
    
    # 清理测试数据
    print("\n🧹 清理测试数据...")
    test_keys = r.keys('list*') + r.keys('queue*') + r.keys('stack*') + \
                r.keys('messages:*') + r.keys('articles*') + r.keys('tasks*') + \
                r.keys('*_stream') + r.keys('*stream*')
    if test_keys:
        r.delete(*test_keys)
    print("✅ 清理完成")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  练习被用户中断")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()

