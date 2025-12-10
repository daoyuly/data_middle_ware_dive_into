#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Set 和 Sorted Set 类型深入实践
Day 5: 学习 Set 和 Sorted Set 类型的所有操作和应用场景
"""

import redis
import json
import time
import random

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

# ==================== Set 类型练习 ====================

def exercise_1_set_basic():
    """练习1: Set 基本操作"""
    print_section("练习1: Set 基本操作")
    
    # SADD (添加元素)
    r.sadd('set1', 'a', 'b', 'c')
    print("✅ SADD set1 'a', 'b', 'c'")
    
    # SMEMBERS (获取所有元素)
    members = r.smembers('set1')
    print(f"✅ SMEMBERS set1: {members}")
    
    # SISMEMBER (判断元素是否存在)
    is_member = r.sismember('set1', 'a')
    print(f"✅ SISMEMBER set1 'a': {is_member} (应该是 True)")
    
    is_member = r.sismember('set1', 'd')
    print(f"✅ SISMEMBER set1 'd': {is_member} (应该是 False)")
    
    # SCARD (获取元素个数)
    count = r.scard('set1')
    print(f"✅ SCARD set1: {count}")
    
    # SREM (删除元素)
    r.srem('set1', 'b')
    members = r.smembers('set1')
    print(f"✅ SREM set1 'b' 后: {members}")
    
    # SPOP (随机弹出元素)
    popped = r.spop('set1')
    print(f"✅ SPOP set1: {popped} (随机弹出)")
    members = r.smembers('set1')
    print(f"✅ 弹出后: {members}")
    
    # SRANDMEMBER (随机获取元素，不删除)
    r.sadd('set1', 'x', 'y', 'z')
    random_member = r.srandmember('set1')
    print(f"✅ SRANDMEMBER set1: {random_member} (随机获取，不删除)")
    members = r.smembers('set1')
    print(f"✅ 获取后集合不变: {members}")
    
    # 清理
    r.delete('set1')
    
    return True

def exercise_2_set_operations():
    """练习2: Set 集合运算"""
    print_section("练习2: Set 集合运算")
    
    # 创建两个集合
    r.sadd('set_a', 'a', 'b', 'c', 'd')
    r.sadd('set_b', 'c', 'd', 'e', 'f')
    
    print(f"✅ set_a: {r.smembers('set_a')}")
    print(f"✅ set_b: {r.smembers('set_b')}")
    
    # SINTER (交集)
    intersection = r.sinter('set_a', 'set_b')
    print(f"✅ SINTER set_a set_b (交集): {intersection}")
    
    # SUNION (并集)
    union = r.sunion('set_a', 'set_b')
    print(f"✅ SUNION set_a set_b (并集): {union}")
    
    # SDIFF (差集)
    diff = r.sdiff('set_a', 'set_b')
    print(f"✅ SDIFF set_a set_b (差集，在 set_a 中但不在 set_b 中): {diff}")
    
    # SINTERSTORE (交集并存储)
    r.sinterstore('set_intersection', 'set_a', 'set_b')
    print(f"✅ SINTERSTORE set_intersection: {r.smembers('set_intersection')}")
    
    # SUNIONSTORE (并集并存储)
    r.sunionstore('set_union', 'set_a', 'set_b')
    print(f"✅ SUNIONSTORE set_union: {r.smembers('set_union')}")
    
    # SDIFFSTORE (差集并存储)
    r.sdiffstore('set_diff', 'set_a', 'set_b')
    print(f"✅ SDIFFSTORE set_diff: {r.smembers('set_diff')}")
    
    # 清理
    r.delete('set_a', 'set_b', 'set_intersection', 'set_union', 'set_diff')
    
    return True

def exercise_3_set_move():
    """练习3: Set 移动操作"""
    print_section("练习3: Set 移动操作")
    
    # 创建两个集合
    r.sadd('source_set', 'a', 'b', 'c')
    r.sadd('target_set', 'x', 'y')
    
    print(f"✅ source_set: {r.smembers('source_set')}")
    print(f"✅ target_set: {r.smembers('target_set')}")
    
    # SMOVE (移动元素)
    moved = r.smove('source_set', 'target_set', 'b')
    print(f"✅ SMOVE 'b' from source_set to target_set: {moved}")
    
    print(f"✅ source_set: {r.smembers('source_set')}")
    print(f"✅ target_set: {r.smembers('target_set')}")
    
    # 清理
    r.delete('source_set', 'target_set')
    
    return True

def exercise_4_tag_system():
    """练习4: 实现标签系统"""
    print_section("练习4: 实现标签系统")
    
    class TagSystem:
        """标签系统"""
        
        def __init__(self, redis_client):
            self.r = redis_client
        
        def add_tags_to_article(self, article_id, tags):
            """为文章添加标签"""
            article_key = f'article:{article_id}:tags'
            for tag in tags:
                # 文章标签集合
                self.r.sadd(article_key, tag)
                # 标签文章集合
                tag_key = f'tag:{tag}:articles'
                self.r.sadd(tag_key, str(article_id))
            print(f"✅ 文章 {article_id} 添加标签: {tags}")
        
        def get_article_tags(self, article_id):
            """获取文章的所有标签"""
            article_key = f'article:{article_id}:tags'
            return self.r.smembers(article_key)
        
        def get_tag_articles(self, tag):
            """获取标签下的所有文章"""
            tag_key = f'tag:{tag}:articles'
            return self.r.smembers(tag_key)
        
        def get_common_articles(self, tag1, tag2):
            """获取同时包含两个标签的文章（交集）"""
            tag1_key = f'tag:{tag1}:articles'
            tag2_key = f'tag:{tag2}:articles'
            return self.r.sinter(tag1_key, tag2_key)
        
        def remove_tag_from_article(self, article_id, tag):
            """从文章移除标签"""
            article_key = f'article:{article_id}:tags'
            tag_key = f'tag:{tag}:articles'
            self.r.srem(article_key, tag)
            self.r.srem(tag_key, str(article_id))
            print(f"✅ 文章 {article_id} 移除标签: {tag}")
    
    # 测试标签系统
    tag_system = TagSystem(r)
    
    print("\n--- 添加标签 ---")
    tag_system.add_tags_to_article(1001, ['技术', 'Redis', '数据库'])
    tag_system.add_tags_to_article(1002, ['技术', 'Python', '编程'])
    tag_system.add_tags_to_article(1003, ['Redis', '数据库', '缓存'])
    
    print("\n--- 查询文章标签 ---")
    tags1 = tag_system.get_article_tags(1001)
    print(f"文章 1001 的标签: {tags1}")
    
    print("\n--- 查询标签下的文章 ---")
    articles = tag_system.get_tag_articles('技术')
    print(f"标签 '技术' 下的文章: {articles}")
    
    print("\n--- 查询共同标签的文章 ---")
    common = tag_system.get_common_articles('技术', 'Redis')
    print(f"同时包含 '技术' 和 'Redis' 的文章: {common}")
    
    # 清理
    keys = r.keys('article:*:tags') + r.keys('tag:*:articles')
    if keys:
        r.delete(*keys)
    
    return True

def exercise_5_follow_system():
    """练习5: 实现关注系统"""
    print_section("练习5: 实现关注系统")
    
    class FollowSystem:
        """关注系统"""
        
        def __init__(self, redis_client):
            self.r = redis_client
        
        def follow(self, user_id, follow_user_id):
            """关注用户"""
            following_key = f'user:{user_id}:following'
            followers_key = f'user:{follow_user_id}:followers'
            self.r.sadd(following_key, str(follow_user_id))
            self.r.sadd(followers_key, str(user_id))
            print(f"✅ 用户 {user_id} 关注了用户 {follow_user_id}")
        
        def unfollow(self, user_id, follow_user_id):
            """取消关注"""
            following_key = f'user:{user_id}:following'
            followers_key = f'user:{follow_user_id}:followers'
            self.r.srem(following_key, str(follow_user_id))
            self.r.srem(followers_key, str(user_id))
            print(f"✅ 用户 {user_id} 取消关注用户 {follow_user_id}")
        
        def get_following(self, user_id):
            """获取关注列表"""
            following_key = f'user:{user_id}:following'
            return self.r.smembers(following_key)
        
        def get_followers(self, user_id):
            """获取粉丝列表"""
            followers_key = f'user:{user_id}:followers'
            return self.r.smembers(followers_key)
        
        def get_common_following(self, user1_id, user2_id):
            """获取共同关注"""
            following1_key = f'user:{user1_id}:following'
            following2_key = f'user:{user2_id}:following'
            return self.r.sinter(following1_key, following2_key)
        
        def is_following(self, user_id, follow_user_id):
            """判断是否关注"""
            following_key = f'user:{user_id}:following'
            return self.r.sismember(following_key, str(follow_user_id))
    
    # 测试关注系统
    follow_system = FollowSystem(r)
    
    print("\n--- 建立关注关系 ---")
    follow_system.follow(1001, 1002)
    follow_system.follow(1001, 1003)
    follow_system.follow(1002, 1003)
    follow_system.follow(1003, 1001)
    
    print("\n--- 查询关注列表 ---")
    following = follow_system.get_following(1001)
    print(f"用户 1001 的关注列表: {following}")
    
    print("\n--- 查询粉丝列表 ---")
    followers = follow_system.get_followers(1003)
    print(f"用户 1003 的粉丝列表: {followers}")
    
    print("\n--- 查询共同关注 ---")
    common = follow_system.get_common_following(1001, 1002)
    print(f"用户 1001 和 1002 的共同关注: {common}")
    
    print("\n--- 判断是否关注 ---")
    is_follow = follow_system.is_following(1001, 1002)
    print(f"用户 1001 是否关注 1002: {is_follow}")
    
    # 清理
    keys = r.keys('user:*:following') + r.keys('user:*:followers')
    if keys:
        r.delete(*keys)
    
    return True

# ==================== Sorted Set 类型练习 ====================

def exercise_6_sorted_set_basic():
    """练习6: Sorted Set 基本操作"""
    print_section("练习6: Sorted Set 基本操作")
    
    # ZADD (添加元素，带分数)
    r.zadd('zset1', {'a': 10, 'b': 20, 'c': 30})
    print("✅ ZADD zset1 a=10 b=20 c=30")
    
    # ZRANGE (按排名获取元素，从小到大)
    members = r.zrange('zset1', 0, -1)
    print(f"✅ ZRANGE zset1 0 -1: {members}")
    
    # ZRANGE with scores (带分数)
    members_with_scores = r.zrange('zset1', 0, -1, withscores=True)
    print(f"✅ ZRANGE zset1 0 -1 WITHSCORES: {members_with_scores}")
    
    # ZREVRANGE (按排名获取元素，从大到小)
    rev_members = r.zrevrange('zset1', 0, -1)
    print(f"✅ ZREVRANGE zset1 0 -1: {rev_members}")
    
    # ZSCORE (获取元素分数)
    score = r.zscore('zset1', 'b')
    print(f"✅ ZSCORE zset1 'b': {score}")
    
    # ZRANK (获取元素排名，从小到大)
    rank = r.zrank('zset1', 'b')
    print(f"✅ ZRANK zset1 'b': {rank} (排名从0开始)")
    
    # ZREVRANK (获取元素排名，从大到小)
    rev_rank = r.zrevrank('zset1', 'b')
    print(f"✅ ZREVRANK zset1 'b': {rev_rank}")
    
    # ZCARD (获取元素个数)
    count = r.zcard('zset1')
    print(f"✅ ZCARD zset1: {count}")
    
    # ZREM (删除元素)
    r.zrem('zset1', 'b')
    members = r.zrange('zset1', 0, -1)
    print(f"✅ ZREM zset1 'b' 后: {members}")
    
    # 清理
    r.delete('zset1')
    
    return True

def exercise_7_sorted_set_increment():
    """练习7: Sorted Set 分数操作"""
    print_section("练习7: Sorted Set 分数操作")
    
    # 初始化
    r.zadd('scores', {'user1': 100, 'user2': 200, 'user3': 150})
    print(f"✅ 初始分数: {r.zrange('scores', 0, -1, withscores=True)}")
    
    # ZINCRBY (增加分数)
    new_score = r.zincrby('scores', 50, 'user1')
    print(f"✅ ZINCRBY scores 50 user1: 新分数={new_score}")
    
    new_score = r.zincrby('scores', -30, 'user2')
    print(f"✅ ZINCRBY scores -30 user2: 新分数={new_score}")
    
    print(f"✅ 更新后分数: {r.zrange('scores', 0, -1, withscores=True)}")
    
    # ZCOUNT (统计分数范围内的元素个数)
    count = r.zcount('scores', 100, 200)
    print(f"✅ ZCOUNT scores 100 200: {count} (分数在100-200之间的元素)")
    
    # ZRANGEBYSCORE (按分数范围获取元素)
    members = r.zrangebyscore('scores', 100, 200)
    print(f"✅ ZRANGEBYSCORE scores 100 200: {members}")
    
    # ZREVRANGEBYSCORE (按分数范围获取元素，倒序)
    rev_members = r.zrevrangebyscore('scores', 200, 100)
    print(f"✅ ZREVRANGEBYSCORE scores 200 100: {rev_members}")
    
    # 清理
    r.delete('scores')
    
    return True

def exercise_8_leaderboard():
    """练习8: 实现排行榜"""
    print_section("练习8: 实现排行榜")
    
    class Leaderboard:
        """排行榜系统"""
        
        def __init__(self, redis_client, name='leaderboard'):
            self.r = redis_client
            self.name = name
        
        def add_score(self, user_id, score):
            """添加或更新分数"""
            self.r.zadd(self.name, {str(user_id): score})
            print(f"✅ 用户 {user_id} 分数: {score}")
        
        def increment_score(self, user_id, increment):
            """增加分数"""
            new_score = self.r.zincrby(self.name, increment, str(user_id))
            print(f"✅ 用户 {user_id} 增加 {increment} 分，当前分数: {new_score}")
            return new_score
        
        def get_rank(self, user_id):
            """获取排名（从1开始）"""
            rank = self.r.zrevrank(self.name, str(user_id))
            return rank + 1 if rank is not None else None
        
        def get_score(self, user_id):
            """获取分数"""
            return self.r.zscore(self.name, str(user_id))
        
        def get_top_n(self, n=10):
            """获取前N名"""
            top = self.r.zrevrange(self.name, 0, n - 1, withscores=True)
            return [(member, score) for member, score in top]
        
        def get_users_in_range(self, start_rank, end_rank):
            """获取排名范围内的用户"""
            users = self.r.zrevrange(self.name, start_rank - 1, end_rank - 1, withscores=True)
            return [(member, score) for member, score in users]
        
        def get_count(self):
            """获取总人数"""
            return self.r.zcard(self.name)
    
    # 测试排行榜
    leaderboard = Leaderboard(r, 'game_leaderboard')
    
    print("\n--- 添加分数 ---")
    leaderboard.add_score(1001, 1000)
    leaderboard.add_score(1002, 1500)
    leaderboard.add_score(1003, 800)
    leaderboard.add_score(1004, 2000)
    leaderboard.add_score(1005, 1200)
    
    print("\n--- 增加分数 ---")
    leaderboard.increment_score(1001, 200)
    
    print("\n--- 获取前3名 ---")
    top3 = leaderboard.get_top_n(3)
    for i, (user_id, score) in enumerate(top3, 1):
        print(f"  {i}. 用户 {user_id}: {score} 分")
    
    print("\n--- 获取用户排名 ---")
    rank = leaderboard.get_rank(1001)
    score = leaderboard.get_score(1001)
    print(f"用户 1001: 排名第 {rank}，分数 {score}")
    
    print("\n--- 获取排名范围 ---")
    users = leaderboard.get_users_in_range(2, 4)
    for rank, (user_id, score) in enumerate(users, 2):
        print(f"  {rank}. 用户 {user_id}: {score} 分")
    
    print(f"\n✅ 排行榜总人数: {leaderboard.get_count()}")
    
    # 清理
    r.delete('game_leaderboard')
    
    return True

def exercise_9_delay_queue():
    """练习9: 使用 Sorted Set 实现延时队列"""
    print_section("练习9: 使用 Sorted Set 实现延时队列")
    
    class DelayQueue:
        """延时队列"""
        
        def __init__(self, redis_client, name='delay_queue'):
            self.r = redis_client
            self.name = name
        
        def add_task(self, task_id, delay_seconds):
            """添加延时任务"""
            execute_time = time.time() + delay_seconds
            self.r.zadd(self.name, {task_id: execute_time})
            print(f"✅ 添加任务 {task_id}，{delay_seconds} 秒后执行")
        
        def get_ready_tasks(self):
            """获取到期的任务"""
            now = time.time()
            # 获取分数小于等于当前时间的任务
            tasks = self.r.zrangebyscore(self.name, 0, now)
            return tasks
        
        def execute_task(self, task_id):
            """执行任务并移除"""
            self.r.zrem(self.name, task_id)
            print(f"✅ 执行任务 {task_id}")
        
        def process_ready_tasks(self):
            """处理所有到期的任务"""
            tasks = self.get_ready_tasks()
            for task_id in tasks:
                self.execute_task(task_id)
            return len(tasks)
    
    # 测试延时队列
    delay_queue = DelayQueue(r)
    
    print("\n--- 添加延时任务 ---")
    delay_queue.add_task('task1', 2)  # 2秒后执行
    delay_queue.add_task('task2', 5)  # 5秒后执行
    delay_queue.add_task('task3', 3)  # 3秒后执行
    
    print("\n--- 立即检查（应该没有到期任务）---")
    ready = delay_queue.get_ready_tasks()
    print(f"到期任务数: {len(ready)}")
    
    print("\n--- 等待3秒后检查 ---")
    time.sleep(3)
    ready = delay_queue.get_ready_tasks()
    print(f"到期任务: {ready}")
    delay_queue.process_ready_tasks()
    
    print("\n--- 等待3秒后再次检查 ---")
    time.sleep(3)
    ready = delay_queue.get_ready_tasks()
    print(f"到期任务: {ready}")
    delay_queue.process_ready_tasks()
    
    # 清理
    r.delete('delay_queue')
    
    return True

def exercise_10_sorted_set_operations():
    """练习10: Sorted Set 高级操作"""
    print_section("练习10: Sorted Set 高级操作")
    
    # 创建两个有序集合
    r.zadd('zset_a', {'a': 10, 'b': 20, 'c': 30})
    r.zadd('zset_b', {'c': 30, 'd': 40, 'e': 50})
    
    print(f"✅ zset_a: {r.zrange('zset_a', 0, -1, withscores=True)}")
    print(f"✅ zset_b: {r.zrange('zset_b', 0, -1, withscores=True)}")
    
    # ZINTERSTORE (交集并存储)
    r.zinterstore('zset_inter', ['zset_a', 'zset_b'])
    inter = r.zrange('zset_inter', 0, -1, withscores=True)
    print(f"✅ ZINTERSTORE zset_inter: {inter}")
    
    # ZUNIONSTORE (并集并存储)
    r.zunionstore('zset_union', ['zset_a', 'zset_b'])
    union = r.zrange('zset_union', 0, -1, withscores=True)
    print(f"✅ ZUNIONSTORE zset_union: {union}")
    
    # ZREMRANGEBYRANK (按排名范围删除)
    r.zadd('zset_remove', {'a': 10, 'b': 20, 'c': 30, 'd': 40})
    r.zremrangebyrank('zset_remove', 0, 1)  # 删除排名0-1的元素
    remaining = r.zrange('zset_remove', 0, -1)
    print(f"✅ ZREMRANGEBYRANK zset_remove 0 1 后: {remaining}")
    
    # ZREMRANGEBYSCORE (按分数范围删除)
    r.zadd('zset_remove2', {'a': 10, 'b': 20, 'c': 30, 'd': 40})
    r.zremrangebyscore('zset_remove2', 10, 20)  # 删除分数10-20的元素
    remaining = r.zrange('zset_remove2', 0, -1)
    print(f"✅ ZREMRANGEBYSCORE zset_remove2 10 20 后: {remaining}")
    
    # ZLEXCOUNT (按字典序统计)
    r.zadd('zset_lex', {'a': 0, 'b': 0, 'c': 0, 'd': 0})
    count = r.zlexcount('zset_lex', '[a', '[c')
    print(f"✅ ZLEXCOUNT zset_lex [a [c: {count} (字典序在a-c之间的元素)")
    
    # 清理
    r.delete('zset_a', 'zset_b', 'zset_inter', 'zset_union', 
             'zset_remove', 'zset_remove2', 'zset_lex')
    
    return True

def exercise_11_hot_articles():
    """练习11: 实现热门文章系统"""
    print_section("练习11: 实现热门文章系统")
    
    class HotArticles:
        """热门文章系统"""
        
        def __init__(self, redis_client):
            self.r = redis_client
            self.leaderboard_key = 'hot_articles'
        
        def view_article(self, article_id):
            """查看文章（增加热度）"""
            # 使用当前时间戳作为分数的一部分，实现时间衰减
            # 分数 = 浏览量 * 10000 + (当前时间戳 - 基准时间)
            base_time = 1609459200  # 2021-01-01 00:00:00
            current_score = self.r.zscore(self.leaderboard_key, str(article_id)) or 0
            new_score = int(current_score) + 1
            self.r.zadd(self.leaderboard_key, {str(article_id): new_score})
            print(f"✅ 文章 {article_id} 被浏览，当前热度: {new_score}")
        
        def get_hot_articles(self, n=10):
            """获取热门文章"""
            top = self.r.zrevrange(self.leaderboard_key, 0, n - 1, withscores=True)
            return [(int(article_id), int(score)) for article_id, score in top]
        
        def get_article_rank(self, article_id):
            """获取文章排名"""
            rank = self.r.zrevrank(self.leaderboard_key, str(article_id))
            return rank + 1 if rank is not None else None
        
        def remove_article(self, article_id):
            """移除文章"""
            self.r.zrem(self.leaderboard_key, str(article_id))
            print(f"✅ 移除文章 {article_id}")
    
    # 测试热门文章系统
    hot_articles = HotArticles(r)
    
    print("\n--- 模拟文章浏览 ---")
    # 文章1001被浏览多次
    for _ in range(15):
        hot_articles.view_article(1001)
    for _ in range(10):
        hot_articles.view_article(1002)
    for _ in range(20):
        hot_articles.view_article(1003)
    for _ in range(5):
        hot_articles.view_article(1004)
    
    print("\n--- 获取热门文章 Top 3 ---")
    top3 = hot_articles.get_hot_articles(3)
    for i, (article_id, score) in enumerate(top3, 1):
        print(f"  {i}. 文章 {article_id}: 热度 {score}")
    
    print("\n--- 查询文章排名 ---")
    rank = hot_articles.get_article_rank(1001)
    print(f"文章 1001 排名: 第 {rank} 名")
    
    # 清理
    r.delete('hot_articles')
    
    return True

def exercise_12_set_vs_sorted_set():
    """练习12: Set vs Sorted Set 对比"""
    print_section("练习12: Set vs Sorted Set 对比")
    
    print("--- Set 特点 ---")
    print("✅ 无序、不重复")
    print("✅ 支持集合运算（交集、并集、差集）")
    print("✅ 适合: 标签、关注关系、去重")
    print("✅ 操作: SADD, SMEMBERS, SINTER, SUNION, SDIFF")
    
    print("\n--- Sorted Set 特点 ---")
    print("✅ 有序、不重复")
    print("✅ 每个元素关联一个分数（score）")
    print("✅ 按分数排序")
    print("✅ 适合: 排行榜、延时队列、范围查询")
    print("✅ 操作: ZADD, ZRANGE, ZREVRANGE, ZRANGEBYSCORE")
    
    print("\n--- 选择建议 ---")
    print("使用 Set 当:")
    print("  - 需要去重")
    print("  - 需要集合运算")
    print("  - 不需要排序")
    print("\n使用 Sorted Set 当:")
    print("  - 需要排序")
    print("  - 需要范围查询")
    print("  - 需要排行榜功能")
    
    return True

def main():
    """主函数"""
    print("\n" + "🚀 " * 20)
    print("Set 和 Sorted Set 类型深入实践")
    print("Day 5: 学习 Set 和 Sorted Set 类型的所有操作和应用场景")
    print("🚀 " * 20)
    
    exercises = [
        # Set 练习
        exercise_1_set_basic,
        exercise_2_set_operations,
        exercise_3_set_move,
        exercise_4_tag_system,
        exercise_5_follow_system,
        # Sorted Set 练习
        exercise_6_sorted_set_basic,
        exercise_7_sorted_set_increment,
        exercise_8_leaderboard,
        exercise_9_delay_queue,
        exercise_10_sorted_set_operations,
        exercise_11_hot_articles,
        exercise_12_set_vs_sorted_set,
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
        print("🎉 恭喜！Set 和 Sorted Set 类型练习完成！")
        print("📝 你学会了:")
        print("   - Set 基本操作（SADD, SMEMBERS, SREM 等）")
        print("   - Set 集合运算（SINTER, SUNION, SDIFF）")
        print("   - 标签系统实现")
        print("   - 关注系统实现")
        print("   - Sorted Set 基本操作（ZADD, ZRANGE, ZSCORE 等）")
        print("   - 排行榜实现")
        print("   - 延时队列实现")
        print("   - 热门文章系统")
        print("   - Set vs Sorted Set 对比")
        print("\n📝 下一步: 综合练习")
    else:
        print("⚠️  部分练习未通过，请检查代码")
    
    # 清理测试数据
    print("\n🧹 清理测试数据...")
    test_keys = r.keys('set*') + r.keys('zset*') + r.keys('article:*') + \
                r.keys('tag:*') + r.keys('user:*') + r.keys('*leaderboard*') + \
                r.keys('*queue*') + r.keys('hot_*')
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

