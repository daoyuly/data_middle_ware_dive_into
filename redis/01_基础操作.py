#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis 基础操作练习
Day 1: 学习 Redis 的基本连接和操作
"""

import redis
import json
from datetime import datetime

# 连接 Redis
# decode_responses=True 表示返回字符串而不是字节
r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def exercise_1_basic_connection():
    """练习1: 基本连接和 ping"""
    print_section("练习1: 基本连接测试")
    
    # 测试连接
    try:
        result = r.ping()
        print(f"✅ Ping 结果: {result}")
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False
    
    # 获取服务器信息
    info = r.info('server')
    print(f"✅ Redis 版本: {info.get('redis_version')}")
    print(f"✅ 运行模式: {info.get('redis_mode')}")
    
    return True

def exercise_2_key_operations():
    """练习2: 键的基本操作"""
    print_section("练习2: 键的基本操作")
    
    # 设置键值
    r.set('name', 'Redis学习者')
    print("✅ 设置键: name = 'Redis学习者'")
    
    # 获取值
    value = r.get('name')
    print(f"✅ 获取值: {value}")
    
    # 检查键是否存在
    exists = r.exists('name')
    print(f"✅ 键是否存在: {exists}")
    
    # 设置多个键
    r.mset({
        'user:1:name': '张三',
        'user:1:age': '25',
        'user:1:city': '北京'
    })
    print("✅ 批量设置键值对")
    
    # 获取多个值
    values = r.mget('user:1:name', 'user:1:age', 'user:1:city')
    print(f"✅ 批量获取值: {values}")
    
    # 删除键
    r.delete('name')
    print("✅ 删除键: name")
    
    # 检查键是否存在（应该不存在了）
    exists = r.exists('name')
    print(f"✅ 键是否存在: {exists} (应该是 False)")
    
    return True

def exercise_3_expire():
    """练习3: 过期时间操作"""
    print_section("练习3: 过期时间操作")
    
    # 设置键并指定过期时间（秒）
    r.setex('temp_key', 10, '临时数据')
    print("✅ 设置键，10秒后过期")
    
    # 查看剩余过期时间
    ttl = r.ttl('temp_key')
    print(f"✅ 剩余过期时间: {ttl} 秒")
    
    # 设置过期时间
    r.set('test_key', 'test_value')
    r.expire('test_key', 5)
    print("✅ 为已存在的键设置过期时间: 5秒")
    
    # 查看剩余过期时间
    ttl = r.ttl('test_key')
    print(f"✅ 剩余过期时间: {ttl} 秒")
    
    # 移除过期时间
    r.persist('test_key')
    ttl = r.ttl('test_key')
    print(f"✅ 移除过期时间后，TTL: {ttl} (应该是 -1，表示永不过期)")
    
    # 清理
    r.delete('test_key', 'temp_key')
    
    return True

def exercise_4_database_operations():
    """练习4: 数据库操作"""
    print_section("练习4: 数据库操作")
    
    # 获取当前数据库键的数量
    size = r.dbsize()
    print(f"✅ 当前数据库键数量: {size}")
    
    # 切换到数据库 1
    r1 = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)
    r1.set('db1_key', 'database 1')
    print("✅ 在数据库 1 中设置键")
    
    # 切换回数据库 0
    r.set('db0_key', 'database 0')
    print("✅ 在数据库 0 中设置键")
    
    # 查看两个数据库的键
    print(f"✅ 数据库 0 键数量: {r.dbsize()}")
    print(f"✅ 数据库 1 键数量: {r1.dbsize()}")
    
    # 清理
    r.delete('db0_key')
    r1.delete('db1_key')
    
    return True

def exercise_5_pipeline():
    """练习5: Pipeline 批量操作"""
    print_section("练习5: Pipeline 批量操作")
    
    # 使用 Pipeline 批量操作（性能更好）
    pipe = r.pipeline()
    
    # 添加多个操作
    for i in range(10):
        pipe.set(f'pipeline_key_{i}', f'value_{i}')
    
    # 执行所有操作
    results = pipe.execute()
    print(f"✅ Pipeline 批量设置 10 个键，返回结果数量: {len(results)}")
    
    # 批量获取
    pipe = r.pipeline()
    for i in range(10):
        pipe.get(f'pipeline_key_{i}')
    
    values = pipe.execute()
    print(f"✅ Pipeline 批量获取 10 个键: {values[:3]}... (显示前3个)")
    
    # 清理
    keys = [f'pipeline_key_{i}' for i in range(10)]
    r.delete(*keys)
    print("✅ 清理测试数据")
    
    return True

def exercise_6_transaction():
    """练习6: 事务操作"""
    print_section("练习6: 事务操作")
    
    # 开始事务
    pipe = r.pipeline()
    pipe.multi()
    
    # 添加操作
    pipe.set('tx_key1', 'value1')
    pipe.set('tx_key2', 'value2')
    pipe.incr('tx_counter')
    
    # 执行事务
    results = pipe.execute()
    print(f"✅ 事务执行完成，结果: {results}")
    
    # 验证结果
    value1 = r.get('tx_key1')
    value2 = r.get('tx_key2')
    counter = r.get('tx_counter')
    print(f"✅ 验证结果: key1={value1}, key2={value2}, counter={counter}")
    
    # 清理
    r.delete('tx_key1', 'tx_key2', 'tx_counter')
    
    return True

def main():
    """主函数"""
    print("\n" + "🚀 " * 20)
    print("Redis 基础操作练习")
    print("Day 1: 环境搭建与基础操作")
    print("🚀 " * 20)
    
    exercises = [
        exercise_1_basic_connection,
        exercise_2_key_operations,
        exercise_3_expire,
        exercise_4_database_operations,
        exercise_5_pipeline,
        exercise_6_transaction,
    ]
    
    results = []
    for exercise in exercises:
        try:
            result = exercise()
            results.append(result)
        except Exception as e:
            print(f"❌ 练习执行失败: {e}")
            results.append(False)
    
    # 总结
    print_section("练习总结")
    passed = sum(results)
    total = len(results)
    print(f"✅ 通过: {passed}/{total}")
    
    if passed == total:
        print("🎉 恭喜！所有基础操作练习完成！")
        print("📝 下一步: 学习 String 类型深入操作")
    else:
        print("⚠️  部分练习未通过，请检查 Redis 服务是否正常运行")
    
    # 清理所有测试数据
    print("\n🧹 清理测试数据...")
    test_keys = r.keys('*test*') + r.keys('*temp*') + r.keys('*pipeline*') + r.keys('*tx*')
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

