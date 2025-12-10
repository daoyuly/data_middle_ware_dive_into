#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hash 类型深入实践
Day 3: 学习 Hash 类型的所有操作和应用场景
"""

import redis
import json
import time

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def exercise_1_hash_basic():
    """练习1: Hash 基本操作"""
    print_section("练习1: Hash 基本操作")
    
    # HSET (设置字段值)
    r.hset('user:1001', 'name', '张三')
    r.hset('user:1001', 'age', '25')
    print("✅ HSET user:1001 name='张三', age='25'")
    
    # HGET (获取字段值)
    name = r.hget('user:1001', 'name')
    age = r.hget('user:1001', 'age')
    print(f"✅ HGET user:1001 name: {name}")
    print(f"✅ HGET user:1001 age: {age}")
    
    # HSETNX (只在字段不存在时设置)
    result = r.hsetnx('user:1001', 'name', '李四')
    print(f"✅ HSETNX user:1001 name (字段已存在): {result} (应该是 False)")
    
    result = r.hsetnx('user:1001', 'email', 'zhangsan@example.com')
    print(f"✅ HSETNX user:1001 email (字段不存在): {result} (应该是 True)")
    
    # HEXISTS (检查字段是否存在)
    exists = r.hexists('user:1001', 'name')
    print(f"✅ HEXISTS user:1001 name: {exists} (应该是 True)")
    
    exists = r.hexists('user:1001', 'phone')
    print(f"✅ HEXISTS user:1001 phone: {exists} (应该是 False)")
    
    # HDEL (删除字段)
    r.hdel('user:1001', 'email')
    print("✅ HDEL user:1001 email")
    
    exists = r.hexists('user:1001', 'email')
    print(f"✅ HEXISTS user:1001 email (删除后): {exists} (应该是 False)")
    
    # 清理
    r.delete('user:1001')
    
    return True

def exercise_2_hash_batch():
    """练习2: Hash 批量操作"""
    print_section("练习2: Hash 批量操作")
    
    # HMSET (批量设置字段) - 注意：Redis 4.0+ 已废弃，使用 HSET
    # 新版本使用 HSET 可以批量设置
    r.hset('user:1002', mapping={
        'name': '李四',
        'age': '28',
        'city': '上海',
        'email': 'lisi@example.com'
    })
    print("✅ HSET 批量设置字段")
    
    # HMGET (批量获取字段值)
    values = r.hmget('user:1002', 'name', 'age', 'city', 'email')
    print(f"✅ HMGET 批量获取: name={values[0]}, age={values[1]}, city={values[2]}, email={values[3]}")
    
    # HGETALL (获取所有字段和值)
    all_data = r.hgetall('user:1002')
    print(f"✅ HGETALL 获取所有数据: {all_data}")
    
    # HKEYS (获取所有字段名)
    keys = r.hkeys('user:1002')
    print(f"✅ HKEYS 获取所有字段名: {keys}")
    
    # HVALS (获取所有值)
    values = r.hvals('user:1002')
    print(f"✅ HVALS 获取所有值: {values}")
    
    # HLEN (获取字段数量)
    length = r.hlen('user:1002')
    print(f"✅ HLEN 字段数量: {length}")
    
    # 清理
    r.delete('user:1002')
    
    return True

def exercise_3_hash_increment():
    """练习3: Hash 数值操作"""
    print_section("练习3: Hash 数值操作")
    
    # 初始化
    r.hset('product:1001', 'stock', '100')
    r.hset('product:1001', 'price', '99.99')
    print("✅ 初始化商品信息: stock=100, price=99.99")
    
    # HINCRBY (整数自增)
    stock = r.hincrby('product:1001', 'stock', 10)
    print(f"✅ HINCRBY stock +10: {stock}")
    
    stock = r.hincrby('product:1001', 'stock', -5)
    print(f"✅ HINCRBY stock -5: {stock}")
    
    # HINCRBYFLOAT (浮点数自增)
    price = r.hincrbyfloat('product:1001', 'price', 10.50)
    print(f"✅ HINCRBYFLOAT price +10.50: {price}")
    
    price = r.hincrbyfloat('product:1001', 'price', -5.25)
    print(f"✅ HINCRBYFLOAT price -5.25: {price}")
    
    # 查看最终值
    final_stock = r.hget('product:1001', 'stock')
    final_price = r.hget('product:1001', 'price')
    print(f"✅ 最终值: stock={final_stock}, price={final_price}")
    
    # 清理
    r.delete('product:1001')
    
    return True

def exercise_4_hash_scan():
    """练习4: Hash 扫描操作（大数据量）"""
    print_section("练习4: Hash 扫描操作")
    
    # 创建一个大 Hash（模拟大数据量）
    for i in range(20):
        r.hset('large_hash', f'field_{i}', f'value_{i}')
    print("✅ 创建包含 20 个字段的 Hash")
    
    # HSCAN (扫描 Hash，类似 SCAN)
    cursor = 0
    all_fields = []
    while True:
        cursor, fields = r.hscan('large_hash', cursor, count=5)
        all_fields.extend(fields)
        print(f"✅ HSCAN 扫描: cursor={cursor}, 本次获取 {len(fields)} 个字段")
        if cursor == 0:
            break
    
    print(f"✅ 总共扫描到 {len(all_fields)} 个字段")
    
    # 清理
    r.delete('large_hash')
    
    return True

def exercise_5_user_info_cache():
    """练习5: 实现用户信息缓存系统"""
    print_section("练习5: 实现用户信息缓存系统")
    
    def get_user_info(user_id, use_cache=True):
        """获取用户信息（使用 Hash 缓存）"""
        cache_key = f'user:{user_id}'
        
        if use_cache:
            # 先查缓存
            cached = r.hgetall(cache_key)
            if cached:
                print(f"✅ 缓存命中: user_id={user_id}")
                # 转换数据类型
                cached['id'] = int(cached.get('id', user_id))
                cached['age'] = int(cached.get('age', 0))
                cached['score'] = float(cached.get('score', 0))
                return cached
        
        # 模拟从数据库查询
        print(f"⏳ 从数据库查询: user_id={user_id}")
        time.sleep(0.1)  # 模拟数据库查询延迟
        
        user_info = {
            'id': user_id,
            'name': f'用户{user_id}',
            'age': 20 + user_id % 50,
            'city': ['北京', '上海', '广州', '深圳'][user_id % 4],
            'email': f'user{user_id}@example.com',
            'score': 100.0 + user_id * 0.5
        }
        
        # 写入缓存，设置过期时间60秒
        if use_cache:
            r.hset(cache_key, mapping={
                'id': str(user_info['id']),
                'name': user_info['name'],
                'age': str(user_info['age']),
                'city': user_info['city'],
                'email': user_info['email'],
                'score': str(user_info['score'])
            })
            r.expire(cache_key, 60)
            print(f"✅ 写入缓存: user_id={user_id}, TTL=60秒")
        
        return user_info
    
    def update_user_info(user_id, field, value):
        """更新用户信息（同时更新缓存）"""
        cache_key = f'user:{user_id}'
        
        # 更新缓存
        r.hset(cache_key, field, str(value))
        print(f"✅ 更新缓存: user_id={user_id}, {field}={value}")
        
        # 这里应该同时更新数据库，但为了演示省略
    
    # 测试缓存
    print("\n--- 第一次查询（缓存未命中）---")
    user1 = get_user_info(1001)
    print(f"用户信息: {user1}")
    
    print("\n--- 第二次查询（缓存命中）---")
    user1_cached = get_user_info(1001)
    print(f"用户信息: {user1_cached}")
    
    print("\n--- 更新用户信息 ---")
    update_user_info(1001, 'age', '30')
    updated_user = get_user_info(1001)
    print(f"更新后用户信息: {updated_user}")
    
    # 查看缓存信息
    ttl = r.ttl('user:1001')
    length = r.hlen('user:1001')
    print(f"\n✅ 缓存信息: TTL={ttl}秒, 字段数={length}")
    
    # 清理
    r.delete('user:1001')
    
    return True

def exercise_6_shopping_cart():
    """练习6: 实现购物车系统"""
    print_section("练习6: 实现购物车系统")
    
    def add_to_cart(user_id, product_id, quantity):
        """添加商品到购物车"""
        cart_key = f'cart:{user_id}'
        r.hset(cart_key, product_id, quantity)
        print(f"✅ 添加商品到购物车: user_id={user_id}, product_id={product_id}, quantity={quantity}")
    
    def update_cart_item(user_id, product_id, quantity):
        """更新购物车商品数量"""
        cart_key = f'cart:{user_id}'
        if quantity <= 0:
            r.hdel(cart_key, product_id)
            print(f"✅ 从购物车删除商品: user_id={user_id}, product_id={product_id}")
        else:
            r.hset(cart_key, product_id, quantity)
            print(f"✅ 更新购物车商品: user_id={user_id}, product_id={product_id}, quantity={quantity}")
    
    def get_cart(user_id):
        """获取购物车所有商品"""
        cart_key = f'cart:{user_id}'
        cart = r.hgetall(cart_key)
        # 转换数量为整数
        cart = {k: int(v) for k, v in cart.items()}
        return cart
    
    def get_cart_count(user_id):
        """获取购物车商品总数"""
        cart_key = f'cart:{user_id}'
        total = sum(int(v) for v in r.hvals(cart_key))
        return total
    
    # 测试购物车
    user_id = 2001
    
    print("\n--- 添加商品到购物车 ---")
    add_to_cart(user_id, 'product:101', 2)
    add_to_cart(user_id, 'product:102', 1)
    add_to_cart(user_id, 'product:103', 3)
    
    print("\n--- 查看购物车 ---")
    cart = get_cart(user_id)
    print(f"购物车内容: {cart}")
    
    print("\n--- 更新商品数量 ---")
    update_cart_item(user_id, 'product:101', 5)
    update_cart_item(user_id, 'product:102', 0)  # 删除商品
    
    print("\n--- 查看更新后的购物车 ---")
    cart = get_cart(user_id)
    print(f"购物车内容: {cart}")
    
    print("\n--- 购物车统计 ---")
    count = get_cart_count(user_id)
    item_count = r.hlen(f'cart:{user_id}')
    print(f"商品种类数: {item_count}")
    print(f"商品总数量: {count}")
    
    # 清理
    r.delete(f'cart:{user_id}')
    
    return True

def exercise_7_object_cache():
    """练习7: 使用 Hash 缓存对象（对比 String）"""
    print_section("练习7: Hash vs String 缓存对象对比")
    
    # 模拟一个复杂的用户对象
    user_obj = {
        'id': 3001,
        'name': '王五',
        'age': 30,
        'profile': {
            'bio': '软件工程师',
            'skills': ['Python', 'Redis', 'Docker']
        },
        'settings': {
            'theme': 'dark',
            'language': 'zh-CN'
        }
    }
    
    print("原始对象:")
    print(json.dumps(user_obj, ensure_ascii=False, indent=2))
    
    # 方式1: 使用 String 存储（JSON 序列化）
    string_key = 'user:string:3001'
    r.set(string_key, json.dumps(user_obj, ensure_ascii=False))
    print(f"\n✅ String 方式: 存储为 JSON 字符串")
    print(f"   存储大小: {r.strlen(string_key)} 字节")
    
    # 方式2: 使用 Hash 存储（扁平化）
    hash_key = 'user:hash:3001'
    r.hset(hash_key, mapping={
        'id': '3001',
        'name': '王五',
        'age': '30',
        'profile_bio': '软件工程师',
        'profile_skills': json.dumps(['Python', 'Redis', 'Docker']),
        'settings_theme': 'dark',
        'settings_language': 'zh-CN'
    })
    print(f"\n✅ Hash 方式: 存储为字段-值对")
    print(f"   字段数量: {r.hlen(hash_key)}")
    
    # 对比：部分更新
    print("\n--- 部分更新对比 ---")
    
    # String 方式：需要读取整个对象，修改，再写回
    user_obj['age'] = 31
    r.set(string_key, json.dumps(user_obj, ensure_ascii=False))
    print("✅ String 方式更新: 需要序列化整个对象")
    
    # Hash 方式：直接更新单个字段
    r.hset(hash_key, 'age', '31')
    print("✅ Hash 方式更新: 只需更新单个字段")
    
    # 对比：部分读取
    print("\n--- 部分读取对比 ---")
    
    # String 方式：需要读取整个对象
    full_obj = json.loads(r.get(string_key))
    age = full_obj['age']
    print(f"✅ String 方式读取 age: 需要反序列化整个对象，age={age}")
    
    # Hash 方式：直接读取单个字段
    age = r.hget(hash_key, 'age')
    print(f"✅ Hash 方式读取 age: 直接读取字段，age={age}")
    
    print("\n--- 总结 ---")
    print("String 方式:")
    print("  ✅ 优点: 简单，适合小对象")
    print("  ❌ 缺点: 更新需要序列化整个对象，浪费网络和内存")
    print("\nHash 方式:")
    print("  ✅ 优点: 可以部分更新和读取，节省网络和内存")
    print("  ✅ 适合: 大对象，需要频繁部分更新的场景")
    
    # 清理
    r.delete(string_key, hash_key)
    
    return True

def exercise_8_session_storage():
    """练习8: 使用 Hash 存储 Session"""
    print_section("练习8: 使用 Hash 存储 Session")
    
    def create_session(session_id, user_id, username):
        """创建 Session"""
        session_key = f'session:{session_id}'
        r.hset(session_key, mapping={
            'user_id': str(user_id),
            'username': username,
            'login_time': str(int(time.time())),
            'last_access': str(int(time.time()))
        })
        r.expire(session_key, 3600)  # 1小时过期
        print(f"✅ 创建 Session: {session_id}")
        return session_key
    
    def update_session_access(session_id):
        """更新 Session 最后访问时间"""
        session_key = f'session:{session_id}'
        r.hset(session_key, 'last_access', str(int(time.time())))
        r.expire(session_key, 3600)  # 刷新过期时间
        print(f"✅ 更新 Session 访问时间: {session_id}")
    
    def get_session(session_id):
        """获取 Session"""
        session_key = f'session:{session_id}'
        session = r.hgetall(session_key)
        if session:
            session['user_id'] = int(session['user_id'])
            session['login_time'] = int(session['login_time'])
            session['last_access'] = int(session['last_access'])
        return session
    
    def destroy_session(session_id):
        """销毁 Session"""
        session_key = f'session:{session_id}'
        r.delete(session_key)
        print(f"✅ 销毁 Session: {session_id}")
    
    # 测试 Session
    session_id = 'sess_abc123'
    
    print("\n--- 创建 Session ---")
    create_session(session_id, 4001, 'testuser')
    session = get_session(session_id)
    print(f"Session 信息: {session}")
    
    print("\n--- 更新 Session 访问时间 ---")
    time.sleep(1)  # 等待1秒
    update_session_access(session_id)
    updated_session = get_session(session_id)
    print(f"更新后 Session: last_access={updated_session['last_access']}")
    
    print("\n--- 查看 Session TTL ---")
    ttl = r.ttl(f'session:{session_id}')
    print(f"Session 剩余过期时间: {ttl} 秒")
    
    print("\n--- 销毁 Session ---")
    destroy_session(session_id)
    session = get_session(session_id)
    print(f"销毁后 Session: {session} (应该是空的)")
    
    return True

def main():
    """主函数"""
    print("\n" + "🚀 " * 20)
    print("Hash 类型深入实践")
    print("Day 3: 学习 Hash 类型的所有操作和应用场景")
    print("🚀 " * 20)
    
    exercises = [
        exercise_1_hash_basic,
        exercise_2_hash_batch,
        exercise_3_hash_increment,
        exercise_4_hash_scan,
        exercise_5_user_info_cache,
        exercise_6_shopping_cart,
        exercise_7_object_cache,
        exercise_8_session_storage,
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
        print("🎉 恭喜！Hash 类型练习完成！")
        print("📝 你学会了:")
        print("   - Hash 基本操作（HSET, HGET, HDEL 等）")
        print("   - Hash 批量操作（HMSET, HMGET, HGETALL 等）")
        print("   - Hash 数值操作（HINCRBY, HINCRBYFLOAT）")
        print("   - 用户信息缓存系统")
        print("   - 购物车系统")
        print("   - Hash vs String 缓存对象对比")
        print("   - Session 存储")
        print("\n📝 下一步: 学习 List 类型")
    else:
        print("⚠️  部分练习未通过，请检查代码")
    
    # 清理测试数据
    print("\n🧹 清理测试数据...")
    test_keys = r.keys('user:*') + r.keys('cart:*') + r.keys('session:*') + r.keys('product:*')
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

