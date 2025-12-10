#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
String 类型深入实践
Day 2: 学习 String 类型的所有操作和应用场景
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

def exercise_1_string_basic():
    """练习1: String 基本操作"""
    print_section("练习1: String 基本操作")
    
    # SET/GET
    r.set('name', 'Redis')
    print(f"✅ SET name='Redis'")
    print(f"✅ GET name: {r.get('name')}")
    
    # SETNX (只在键不存在时设置)
    result = r.setnx('name', 'NewRedis')
    print(f"✅ SETNX name (键已存在): {result} (应该是 False)")
    
    result = r.setnx('new_key', 'NewValue')
    print(f"✅ SETNX new_key (键不存在): {result} (应该是 True)")
    
    # GETSET (设置新值并返回旧值)
    old_value = r.getset('name', 'NewRedis')
    print(f"✅ GETSET name: 旧值={old_value}, 新值={r.get('name')}")
    
    # 清理
    r.delete('name', 'new_key')
    
    return True

def exercise_2_string_append():
    """练习2: 字符串追加"""
    print_section("练习2: 字符串追加操作")
    
    r.set('message', 'Hello')
    print(f"✅ 初始值: {r.get('message')}")
    
    # APPEND
    length = r.append('message', ' World')
    print(f"✅ APPEND ' World' 后长度: {length}")
    print(f"✅ 当前值: {r.get('message')}")
    
    # STRLEN
    length = r.strlen('message')
    print(f"✅ 字符串长度: {length}")
    
    # 清理
    r.delete('message')
    
    return True

def exercise_3_string_increment():
    """练习3: 数值操作（计数器）"""
    print_section("练习3: 数值操作 - 实现计数器")
    
    # 初始化计数器
    r.set('counter', 0)
    print(f"✅ 初始化计数器: {r.get('counter')}")
    
    # INCR (自增1)
    for i in range(5):
        value = r.incr('counter')
        print(f"✅ INCR 后: {value}")
    
    # INCRBY (自增指定值)
    value = r.incrby('counter', 10)
    print(f"✅ INCRBY 10 后: {value}")
    
    # DECR (自减1)
    value = r.decr('counter')
    print(f"✅ DECR 后: {value}")
    
    # DECRBY (自减指定值)
    value = r.decrby('counter', 5)
    print(f"✅ DECRBY 5 后: {value}")
    
    # INCRBYFLOAT (浮点数自增)
    r.set('float_counter', 1.5)
    value = r.incrbyfloat('float_counter', 0.3)
    print(f"✅ INCRBYFLOAT 0.3 后: {value}")
    
    # 清理
    r.delete('counter', 'float_counter')
    
    return True

def exercise_4_string_range():
    """练习4: 字符串范围操作"""
    print_section("练习4: 字符串范围操作")
    
    r.set('text', 'Hello Redis World')
    print(f"✅ 原始字符串: {r.get('text')}")
    
    # GETRANGE (获取子字符串)
    substring = r.getrange('text', 0, 4)  # 索引 0-4
    print(f"✅ GETRANGE(0, 4): '{substring}'")
    
    substring = r.getrange('text', -5, -1)  # 最后5个字符
    print(f"✅ GETRANGE(-5, -1): '{substring}'")
    
    # SETRANGE (设置子字符串)
    r.setrange('text', 6, 'Python')  # 从索引6开始替换
    print(f"✅ SETRANGE(6, 'Python') 后: {r.get('text')}")
    
    # 清理
    r.delete('text')
    
    return True

def exercise_5_string_bitmap():
    """练习5: 位操作（BitMap）"""
    print_section("练习5: 位操作 - BitMap")
    
    # SETBIT (设置位)
    r.setbit('bitmap', 0, 1)  # 第0位设为1
    r.setbit('bitmap', 1, 1)  # 第1位设为1
    r.setbit('bitmap', 2, 0)  # 第2位设为0
    r.setbit('bitmap', 3, 1)  # 第3位设为1
    print("✅ 设置位图: 位0=1, 位1=1, 位2=0, 位3=1")
    
    # GETBIT (获取位)
    bit0 = r.getbit('bitmap', 0)
    bit2 = r.getbit('bitmap', 2)
    print(f"✅ GETBIT(0): {bit0}, GETBIT(2): {bit2}")
    
    # BITCOUNT (统计1的个数)
    count = r.bitcount('bitmap')
    print(f"✅ BITCOUNT: {count} (应该有3个1)")
    
    # BITPOS (查找第一个1或0的位置)
    pos = r.bitpos('bitmap', 1)  # 第一个1的位置
    print(f"✅ BITPOS(1): {pos} (第一个1的位置)")
    
    # 清理
    r.delete('bitmap')
    
    return True

def exercise_6_cache_implementation():
    """练习6: 实现简单的缓存系统"""
    print_section("练习6: 实现简单的缓存系统")
    
    def get_user_info(user_id, use_cache=True):
        """获取用户信息（带缓存）"""
        cache_key = f'user:{user_id}:info'
        
        if use_cache:
            # 先查缓存
            cached = r.get(cache_key)
            if cached:
                print(f"✅ 缓存命中: user_id={user_id}")
                return json.loads(cached)
        
        # 模拟从数据库查询
        print(f"⏳ 从数据库查询: user_id={user_id}")
        time.sleep(0.1)  # 模拟数据库查询延迟
        
        user_info = {
            'id': user_id,
            'name': f'用户{user_id}',
            'age': 20 + user_id,
            'city': '北京'
        }
        
        # 写入缓存，设置过期时间30秒
        if use_cache:
            r.setex(cache_key, 30, json.dumps(user_info))
            print(f"✅ 写入缓存: user_id={user_id}, TTL=30秒")
        
        return user_info
    
    # 测试缓存
    print("\n--- 第一次查询（缓存未命中）---")
    user1 = get_user_info(1001)
    print(f"用户信息: {user1}")
    
    print("\n--- 第二次查询（缓存命中）---")
    user1_cached = get_user_info(1001)
    print(f"用户信息: {user1_cached}")
    
    # 查看缓存
    ttl = r.ttl('user:1001:info')
    print(f"\n✅ 缓存剩余过期时间: {ttl} 秒")
    
    # 清理
    r.delete('user:1001:info')
    
    return True

def exercise_7_counter_implementation():
    """练习7: 实现文章阅读量计数器"""
    print_section("练习7: 实现文章阅读量计数器")
    
    def increment_article_views(article_id):
        """增加文章阅读量"""
        key = f'article:{article_id}:views'
        views = r.incr(key)
        return views
    
    def get_article_views(article_id):
        """获取文章阅读量"""
        key = f'article:{article_id}:views'
        views = r.get(key)
        return int(views) if views else 0
    
    # 模拟多用户访问
    article_id = 1001
    print(f"📰 文章 {article_id} 阅读量统计:")
    
    for i in range(10):
        views = increment_article_views(article_id)
        print(f"  访问 {i+1}: 当前阅读量 = {views}")
    
    total_views = get_article_views(article_id)
    print(f"\n✅ 文章 {article_id} 总阅读量: {total_views}")
    
    # 清理
    r.delete(f'article:{article_id}:views')
    
    return True

def exercise_8_distributed_lock_simple():
    """练习8: 简单的分布式锁实现"""
    print_section("练习8: 简单的分布式锁（使用 SETNX）")
    
    lock_key = 'resource:lock'
    lock_timeout = 10  # 锁超时时间（秒）
    
    def acquire_lock(lock_key, timeout=10):
        """获取锁"""
        # 使用 SETNX 实现锁
        # 如果键不存在，设置并返回 True
        # 如果键存在，返回 False
        result = r.setnx(lock_key, 'locked')
        if result:
            r.expire(lock_key, timeout)
            print(f"✅ 成功获取锁: {lock_key}")
        else:
            print(f"❌ 获取锁失败: {lock_key} (已被其他进程占用)")
        return result
    
    def release_lock(lock_key):
        """释放锁"""
        result = r.delete(lock_key)
        if result:
            print(f"✅ 成功释放锁: {lock_key}")
        else:
            print(f"❌ 释放锁失败: {lock_key}")
        return result
    
    # 测试获取锁
    print("\n--- 第一次获取锁 ---")
    lock1 = acquire_lock(lock_key, lock_timeout)
    
    print("\n--- 第二次获取锁（应该失败）---")
    lock2 = acquire_lock(lock_key, lock_timeout)
    
    print("\n--- 释放锁 ---")
    release_lock(lock_key)
    
    print("\n--- 释放后再次获取锁 ---")
    lock3 = acquire_lock(lock_key, lock_timeout)
    release_lock(lock_key)
    
    return True

def main():
    """主函数"""
    print("\n" + "🚀 " * 20)
    print("String 类型深入实践")
    print("Day 2: 学习 String 类型的所有操作和应用场景")
    print("🚀 " * 20)
    
    exercises = [
        exercise_1_string_basic,
        exercise_2_string_append,
        exercise_3_string_increment,
        exercise_4_string_range,
        exercise_5_string_bitmap,
        exercise_6_cache_implementation,
        exercise_7_counter_implementation,
        exercise_8_distributed_lock_simple,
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
        print("🎉 恭喜！String 类型练习完成！")
        print("📝 你学会了:")
        print("   - String 基本操作")
        print("   - 计数器实现")
        print("   - 缓存系统实现")
        print("   - 简单的分布式锁")
        print("\n📝 下一步: 学习 Hash 类型")
    else:
        print("⚠️  部分练习未通过，请检查代码")
    
    # 清理测试数据
    print("\n🧹 清理测试数据...")
    test_keys = r.keys('user:*') + r.keys('article:*') + r.keys('resource:*')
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

