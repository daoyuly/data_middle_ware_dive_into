#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis 缓存失效机制深入实践
深入理解 TTL、过期删除策略和内存淘汰策略
"""

import redis
import json
import time
import random
import threading

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def exercise_1_ttl_mechanism():
    """练习1: TTL 过期机制详解"""
    print_section("练习1: TTL 过期机制详解")
    
    # 方式1: SETEX - 创建时设置过期时间
    r.setex('key1', 5, 'value1')
    ttl1 = r.ttl('key1')
    print(f"✅ SETEX key1 5 'value1': TTL={ttl1} 秒")
    
    # 方式2: SET with EX - 创建时设置过期时间
    r.set('key2', 'value2', ex=5)
    ttl2 = r.ttl('key2')
    print(f"✅ SET key2 'value2' EX 5: TTL={ttl2} 秒")
    
    # 方式3: SET with PX - 创建时设置过期时间（毫秒）
    r.set('key3', 'value3', px=5000)
    ttl3 = r.pttl('key3')
    print(f"✅ SET key3 'value3' PX 5000: TTL={ttl3} 毫秒")
    
    # 方式4: EXPIRE - 为已存在的键设置过期时间
    r.set('key4', 'value4')
    r.expire('key4', 5)
    ttl4 = r.ttl('key4')
    print(f"✅ EXPIRE key4 5: TTL={ttl4} 秒")
    
    # 方式5: PEXPIRE - 毫秒级过期时间
    r.set('key5', 'value5')
    r.pexpire('key5', 5000)
    ttl5 = r.pttl('key5')
    print(f"✅ PEXPIRE key5 5000: TTL={ttl5} 毫秒")
    
    # 查看 TTL 的不同返回值
    print("\n--- TTL 返回值说明 ---")
    print(f"✅ key1 TTL: {r.ttl('key1')} (正数：剩余秒数)")
    
    r.set('no_expire', 'value')
    print(f"✅ no_expire TTL: {r.ttl('no_expire')} (-1：未设置过期时间)")
    
    print(f"✅ not_exist TTL: {r.ttl('not_exist')} (-2：键不存在)")
    
    # 移除过期时间
    r.persist('key4')
    ttl4_after = r.ttl('key4')
    print(f"\n✅ PERSIST key4 后 TTL: {ttl4_after} (-1：已移除过期时间)")
    
    # 清理
    r.delete('key1', 'key2', 'key3', 'key4', 'key5', 'no_expire')
    
    return True

def exercise_2_lazy_expiration():
    """练习2: 惰性删除机制演示"""
    print_section("练习2: 惰性删除机制演示")
    
    print("--- 惰性删除：访问时检查并删除过期键 ---")
    
    # 设置一个5秒后过期的键
    r.setex('lazy_key', 5, 'lazy_value')
    print(f"✅ 设置键 lazy_key，5秒后过期")
    print(f"✅ 当前 TTL: {r.ttl('lazy_key')} 秒")
    
    # 3秒后访问（未过期）
    time.sleep(3)
    value1 = r.get('lazy_key')
    ttl1 = r.ttl('lazy_key')
    print(f"\n✅ 3秒后访问: value={value1}, TTL={ttl1} 秒 (键未过期)")
    
    # 再等3秒后访问（已过期）
    time.sleep(3)
    value2 = r.get('lazy_key')
    ttl2 = r.ttl('lazy_key')
    print(f"✅ 6秒后访问: value={value2}, TTL={ttl2} (键已过期并被删除)")
    
    print("\n--- 惰性删除的特点 ---")
    print("✅ 优点: 只在访问时检查，对 CPU 友好")
    print("❌ 缺点: 如果键不被访问，会一直占用内存")
    
    return True

def exercise_3_periodic_expiration():
    """练习3: 定期删除机制演示"""
    print_section("练习3: 定期删除机制演示")
    
    print("--- 定期删除：定期扫描并删除过期键 ---")
    
    # 创建多个过期键
    expired_keys = []
    for i in range(10):
        key = f'periodic_key_{i}'
        r.setex(key, 3, f'value_{i}')
        expired_keys.append(key)
    
    print(f"✅ 创建了 {len(expired_keys)} 个键，3秒后过期")
    
    # 等待过期
    print("\n⏳ 等待键过期（3秒）...")
    time.sleep(4)
    
    # 检查哪些键被定期删除清理了
    remaining = []
    for key in expired_keys:
        if r.exists(key):
            remaining.append(key)
    
    deleted_count = len(expired_keys) - len(remaining)
    print(f"✅ 定期删除清理了 {deleted_count}/{len(expired_keys)} 个过期键")
    
    if remaining:
        print(f"⚠️  仍有 {len(remaining)} 个键未被清理（可能未被定期删除扫描到）")
        # 手动访问触发惰性删除
        for key in remaining:
            r.get(key)  # 触发惰性删除
        print("✅ 通过访问触发惰性删除，清理剩余键")
    
    print("\n--- 定期删除的特点 ---")
    print("✅ 优点: 主动清理，不依赖访问")
    print("❌ 缺点: 可能漏掉一些过期键，需要惰性删除补充")
    
    # 清理
    for key in expired_keys:
        r.delete(key)
    
    return True

def exercise_4_memory_eviction():
    """练习4: 内存淘汰策略演示"""
    print_section("练习4: 内存淘汰策略演示")
    
    print("--- 查看当前内存配置 ---")
    info = r.info('memory')
    maxmemory = info.get('maxmemory', 0)
    maxmemory_human = info.get('maxmemory_human', '0B')
    maxmemory_policy = info.get('maxmemory_policy', 'noeviction')
    used_memory_human = info.get('used_memory_human', '0B')
    
    print(f"✅ 最大内存: {maxmemory_human} ({maxmemory} 字节)")
    print(f"✅ 当前使用: {used_memory_human}")
    print(f"✅ 淘汰策略: {maxmemory_policy}")
    
    if maxmemory == 0:
        print("\n⚠️  未设置 maxmemory，无法演示内存淘汰")
        print("💡 提示: 可以在 redis.conf 中设置 maxmemory 和 maxmemory-policy")
        return True
    
    print("\n--- 内存淘汰策略说明 ---")
    strategies = {
        'noeviction': '不淘汰，写入操作报错',
        'allkeys-lru': '从所有键中淘汰最近最少使用的',
        'volatile-lru': '从设置了过期时间的键中淘汰最近最少使用的',
        'allkeys-random': '从所有键中随机淘汰',
        'volatile-random': '从设置了过期时间的键中随机淘汰',
        'volatile-ttl': '从设置了过期时间的键中淘汰即将过期的',
        'volatile-lfu': '从设置了过期时间的键中淘汰最不经常使用的',
        'allkeys-lfu': '从所有键中淘汰最不经常使用的'
    }
    
    for strategy, desc in strategies.items():
        marker = "👉" if strategy == maxmemory_policy else "  "
        print(f"{marker} {strategy}: {desc}")
    
    # 查看淘汰统计
    stats = r.info('stats')
    evicted_keys = stats.get('evicted_keys', 0)
    print(f"\n✅ 已淘汰键数: {evicted_keys}")
    
    return True

def exercise_5_cache_penetration_prevention():
    """练习5: 缓存穿透防护"""
    print_section("练习5: 缓存穿透防护")
    
    def get_user(user_id, use_cache=True):
        """获取用户信息（防止缓存穿透）"""
        cache_key = f'user:{user_id}'
        
        if use_cache:
            cached = r.get(cache_key)
            if cached is not None:
                if cached == 'NULL':  # 空值标记
                    print(f"✅ 缓存命中（空值）: user_id={user_id}")
                    return None
                print(f"✅ 缓存命中: user_id={user_id}")
                return json.loads(cached)
        
        # 模拟数据库查询
        print(f"⏳ 查询数据库: user_id={user_id}")
        time.sleep(0.1)
        
        # 模拟：user_id > 1000 的用户不存在
        if user_id > 1000:
            user = None
        else:
            user = {'id': user_id, 'name': f'用户{user_id}'}
        
        # 写入缓存
        if use_cache:
            if user:
                # 存在：缓存数据，设置较长过期时间
                r.setex(cache_key, 3600, json.dumps(user))
                print(f"✅ 缓存数据: user_id={user_id}, TTL=3600秒")
            else:
                # 不存在：缓存空值，设置较短过期时间（防止穿透）
                r.setex(cache_key, 60, 'NULL')
                print(f"✅ 缓存空值: user_id={user_id}, TTL=60秒（防止穿透）")
        
        return user
    
    print("--- 测试缓存穿透防护 ---")
    
    # 查询存在的用户
    print("\n1. 查询存在的用户 (user_id=100):")
    user1 = get_user(100)
    print(f"   结果: {user1}")
    
    # 再次查询（缓存命中）
    print("\n2. 再次查询 (user_id=100):")
    user1_cached = get_user(100)
    print(f"   结果: {user1_cached}")
    
    # 查询不存在的用户
    print("\n3. 查询不存在的用户 (user_id=2000):")
    user2 = get_user(2000)
    print(f"   结果: {user2}")
    
    # 再次查询（缓存空值）
    print("\n4. 再次查询 (user_id=2000):")
    user2_cached = get_user(2000)
    print(f"   结果: {user2_cached} (缓存空值，不会查询数据库)")
    
    # 查看缓存
    ttl1 = r.ttl('user:100')
    ttl2 = r.ttl('user:2000')
    print(f"\n✅ user:100 TTL: {ttl1} 秒（数据缓存）")
    print(f"✅ user:2000 TTL: {ttl2} 秒（空值缓存，较短）")
    
    # 清理
    r.delete('user:100', 'user:2000')
    
    return True

def exercise_6_cache_avalanche_prevention():
    """练习6: 缓存雪崩防护"""
    print_section("练习6: 缓存雪崩防护")
    
    def set_cache_random_ttl(key, value, base_ttl=3600):
        """设置缓存，使用随机过期时间（防止雪崩）"""
        # 基础过期时间 ± 20% 随机
        random_offset = random.randint(-base_ttl//5, base_ttl//5)
        ttl = base_ttl + random_offset
        r.setex(key, ttl, value)
        return ttl
    
    print("--- 对比：固定过期时间 vs 随机过期时间 ---")
    
    # 方式1: 固定过期时间（可能导致雪崩）
    print("\n❌ 固定过期时间（可能导致雪崩）:")
    for i in range(5):
        key = f'fixed_cache_{i}'
        r.setex(key, 3600, f'value_{i}')
        ttl = r.ttl(key)
        print(f"  {key}: TTL={ttl} 秒")
    
    # 方式2: 随机过期时间（防止雪崩）
    print("\n✅ 随机过期时间（防止雪崩）:")
    for i in range(5):
        key = f'random_cache_{i}'
        ttl = set_cache_random_ttl(key, f'value_{i}', base_ttl=3600)
        print(f"  {key}: TTL={ttl} 秒")
    
    print("\n--- 优势对比 ---")
    print("固定过期时间:")
    print("  ❌ 所有键同时过期，可能导致数据库压力激增")
    print("随机过期时间:")
    print("  ✅ 过期时间分散，避免同时过期")
    print("  ✅ 平滑过渡，减少数据库压力")
    
    # 清理
    for i in range(5):
        r.delete(f'fixed_cache_{i}', f'random_cache_{i}')
    
    return True

def exercise_7_hot_data_strategy():
    """练习7: 热点数据策略"""
    print_section("练习7: 热点数据策略")
    
    def get_hot_article(article_id, strategy='never_expire'):
        """获取热点文章（不同策略）"""
        cache_key = f'article:{article_id}'
        
        # 先查缓存
        cached = r.get(cache_key)
        if cached:
            print(f"✅ 缓存命中: article_id={article_id}")
            return json.loads(cached)
        
        # 模拟数据库查询
        print(f"⏳ 查询数据库: article_id={article_id}")
        time.sleep(0.1)
        
        article = {
            'id': article_id,
            'title': f'热点文章 {article_id}',
            'views': 10000 + article_id
        }
        
        # 根据策略设置缓存
        if strategy == 'never_expire':
            # 策略1: 永不过期
            r.set(cache_key, json.dumps(article))
            print(f"✅ 缓存设置: 永不过期")
        elif strategy == 'long_ttl':
            # 策略2: 很长过期时间
            r.setex(cache_key, 86400 * 7, json.dumps(article))  # 7天
            print(f"✅ 缓存设置: TTL=7天")
        elif strategy == 'async_refresh':
            # 策略3: 设置过期时间，但异步刷新
            r.setex(cache_key, 3600, json.dumps(article))  # 1小时
            print(f"✅ 缓存设置: TTL=1小时（异步刷新）")
        
        return article
    
    print("--- 热点数据策略对比 ---")
    
    print("\n1. 永不过期策略:")
    article1 = get_hot_article(1001, 'never_expire')
    ttl1 = r.ttl('article:1001')
    print(f"   TTL: {ttl1} (-1 表示永不过期)")
    
    print("\n2. 长过期时间策略:")
    article2 = get_hot_article(1002, 'long_ttl')
    ttl2 = r.ttl('article:1002')
    print(f"   TTL: {ttl2} 秒")
    
    print("\n3. 异步刷新策略:")
    article3 = get_hot_article(1003, 'async_refresh')
    ttl3 = r.ttl('article:1003')
    print(f"   TTL: {ttl3} 秒")
    
    print("\n--- 策略选择建议 ---")
    print("永不过期:")
    print("  ✅ 优点: 不会过期，性能最好")
    print("  ❌ 缺点: 需要手动更新，可能数据不一致")
    print("\n长过期时间:")
    print("  ✅ 优点: 平衡性能和一致性")
    print("  ✅ 适合: 更新频率低的热点数据")
    print("\n异步刷新:")
    print("  ✅ 优点: 保证数据新鲜度")
    print("  ✅ 适合: 更新频率高的热点数据")
    
    # 清理
    r.delete('article:1001', 'article:1002', 'article:1003')
    
    return True

def exercise_8_monitoring_expiration():
    """练习8: 监控过期和淘汰"""
    print_section("练习8: 监控过期和淘汰")
    
    def get_expiration_stats():
        """获取过期和淘汰统计"""
        info = r.info('stats')
        server_info = r.info('server')
        
        stats = {
            'expired_keys': info.get('expired_keys', 0),
            'evicted_keys': info.get('evicted_keys', 0),
            'keyspace_hits': info.get('keyspace_hits', 0),
            'keyspace_misses': info.get('keyspace_misses', 0),
            'redis_version': server_info.get('redis_version', 'unknown')
        }
        
        # 计算命中率
        total_requests = stats['keyspace_hits'] + stats['keyspace_misses']
        if total_requests > 0:
            hit_rate = stats['keyspace_hits'] / total_requests * 100
            stats['hit_rate'] = hit_rate
        else:
            stats['hit_rate'] = 0
        
        return stats
    
    print("--- 过期和淘汰统计 ---")
    stats = get_expiration_stats()
    
    print(f"✅ Redis 版本: {stats['redis_version']}")
    print(f"✅ 过期键数: {stats['expired_keys']}")
    print(f"✅ 淘汰键数: {stats['evicted_keys']}")
    print(f"✅ 缓存命中: {stats['keyspace_hits']}")
    print(f"✅ 缓存未命中: {stats['keyspace_misses']}")
    print(f"✅ 命中率: {stats['hit_rate']:.2f}%")
    
    print("\n--- 监控建议 ---")
    print("1. 定期检查过期键数，如果过多可能需要调整 hz 参数")
    print("2. 监控淘汰键数，如果频繁淘汰可能需要增加内存或优化策略")
    print("3. 关注缓存命中率，低于 80% 可能需要优化缓存策略")
    
    return True

def exercise_9_ttl_precision():
    """练习9: TTL 精度测试"""
    print_section("练习9: TTL 精度测试")
    
    print("--- 测试秒级和毫秒级精度 ---")
    
    # 秒级精度
    r.setex('sec_key', 5, 'value')
    ttl_sec = r.ttl('sec_key')
    pttl_sec = r.pttl('sec_key')
    print(f"✅ 秒级设置: TTL={ttl_sec}秒, PTTL={pttl_sec}毫秒")
    
    # 毫秒级精度
    r.set('msec_key', 'value', px=5000)
    ttl_msec = r.ttl('msec_key')
    pttl_msec = r.pttl('msec_key')
    print(f"✅ 毫秒级设置: TTL={ttl_msec}秒, PTTL={pttl_msec}毫秒")
    
    print("\n--- 精度说明 ---")
    print("秒级精度 (EXPIRE, SETEX):")
    print("  - 最小单位: 1 秒")
    print("  - 适合: 大多数业务场景")
    print("\n毫秒级精度 (PEXPIRE, SET with PX):")
    print("  - 最小单位: 1 毫秒")
    print("  - 适合: 需要精确控制的场景")
    
    # 清理
    r.delete('sec_key', 'msec_key')
    
    return True

def exercise_10_practical_cache_system():
    """练习10: 完整的缓存系统实现"""
    print_section("练习10: 完整的缓存系统实现")
    
    class SmartCache:
        """智能缓存系统"""
        
        def __init__(self, redis_client, default_ttl=3600):
            self.r = redis_client
            self.default_ttl = default_ttl
        
        def get(self, key):
            """获取缓存"""
            cached = self.r.get(key)
            if cached:
                if cached == 'NULL':
                    return None
                return json.loads(cached)
            return None
        
        def set(self, key, value, ttl=None, is_null=False):
            """设置缓存"""
            if ttl is None:
                ttl = self.default_ttl
            
            # 空值使用较短过期时间
            if is_null:
                ttl = min(ttl, 60)
            
            if is_null:
                self.r.setex(key, ttl, 'NULL')
            else:
                self.r.setex(key, ttl, json.dumps(value))
        
        def set_with_random_ttl(self, key, value, base_ttl=None):
            """设置缓存，使用随机过期时间（防止雪崩）"""
            if base_ttl is None:
                base_ttl = self.default_ttl
            
            random_offset = random.randint(-base_ttl//5, base_ttl//5)
            ttl = base_ttl + random_offset
            self.r.setex(key, ttl, json.dumps(value))
            return ttl
        
        def delete(self, key):
            """删除缓存"""
            self.r.delete(key)
        
        def get_ttl(self, key):
            """获取剩余过期时间"""
            return self.r.ttl(key)
    
    # 测试智能缓存
    cache = SmartCache(r, default_ttl=3600)
    
    print("--- 测试智能缓存系统 ---")
    
    # 1. 正常缓存
    cache.set('user:100', {'id': 100, 'name': '张三'}, ttl=3600)
    user = cache.get('user:100')
    print(f"✅ 缓存用户: {user}")
    print(f"✅ TTL: {cache.get_ttl('user:100')} 秒")
    
    # 2. 空值缓存（较短过期时间）
    cache.set('user:999', None, is_null=True)
    print(f"✅ 空值缓存 TTL: {cache.get_ttl('user:999')} 秒（较短）")
    
    # 3. 随机过期时间（防止雪崩）
    ttl = cache.set_with_random_ttl('article:100', {'id': 100, 'title': '文章'})
    print(f"✅ 随机 TTL: {ttl} 秒")
    
    # 清理
    cache.delete('user:100')
    cache.delete('user:999')
    cache.delete('article:100')
    
    return True

def main():
    """主函数"""
    print("\n" + "🚀 " * 20)
    print("Redis 缓存失效机制深入实践")
    print("深入理解 TTL、过期删除策略和内存淘汰策略")
    print("🚀 " * 20)
    
    exercises = [
        exercise_1_ttl_mechanism,
        exercise_2_lazy_expiration,
        exercise_3_periodic_expiration,
        exercise_4_memory_eviction,
        exercise_5_cache_penetration_prevention,
        exercise_6_cache_avalanche_prevention,
        exercise_7_hot_data_strategy,
        exercise_8_monitoring_expiration,
        exercise_9_ttl_precision,
        exercise_10_practical_cache_system,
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
        print("🎉 恭喜！缓存失效机制实践完成！")
        print("📝 你学会了:")
        print("   - TTL 过期机制的多种设置方式")
        print("   - 惰性删除和定期删除的工作原理")
        print("   - 内存淘汰策略的选择")
        print("   - 缓存穿透、雪崩的防护")
        print("   - 热点数据的缓存策略")
        print("   - 监控和优化缓存失效")
    else:
        print("⚠️  部分练习未通过，请检查代码")
    
    # 清理测试数据
    print("\n🧹 清理测试数据...")
    test_keys = r.keys('*key*') + r.keys('*cache*') + r.keys('user:*') + \
                r.keys('article:*') + r.keys('*periodic*')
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

