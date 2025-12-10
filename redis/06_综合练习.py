#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis 综合练习 - 博客系统缓存实现
Day 6: 综合运用所有学到的 Redis 知识，实现一个完整的博客系统缓存
"""

import redis
import json
import time
import random
import hashlib

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

# ==================== 模拟数据库 ====================

class MockDatabase:
    """模拟数据库"""
    
    def __init__(self):
        self.articles = {}
        self.users = {}
        self.comments = {}
        self._init_data()
    
    def _init_data(self):
        """初始化测试数据"""
        # 初始化文章
        for i in range(1, 21):
            self.articles[i] = {
                'id': i,
                'title': f'文章标题 {i}',
                'content': f'这是文章 {i} 的内容...',
                'author_id': (i % 5) + 1,
                'tags': [f'标签{(i % 3) + 1}', f'标签{(i % 5) + 1}'],
                'views': random.randint(10, 1000),
                'likes': random.randint(0, 100),
                'created_at': time.time() - i * 3600
            }
        
        # 初始化用户
        for i in range(1, 6):
            self.users[i] = {
                'id': i,
                'username': f'user{i}',
                'email': f'user{i}@example.com',
                'avatar': f'avatar_{i}.jpg'
            }
    
    def get_article(self, article_id):
        """获取文章"""
        time.sleep(0.01)  # 模拟数据库查询延迟
        return self.articles.get(article_id)
    
    def get_user(self, user_id):
        """获取用户"""
        time.sleep(0.01)
        return self.users.get(user_id)
    
    def get_articles_by_tag(self, tag):
        """根据标签获取文章"""
        time.sleep(0.01)
        return [a for a in self.articles.values() if tag in a['tags']]
    
    def get_recent_articles(self, limit=10):
        """获取最近文章"""
        time.sleep(0.01)
        articles = sorted(self.articles.values(), 
                         key=lambda x: x['created_at'], reverse=True)
        return articles[:limit]
    
    def increment_article_views(self, article_id):
        """增加文章浏览量"""
        if article_id in self.articles:
            self.articles[article_id]['views'] += 1
            return self.articles[article_id]['views']
        return None

# 全局数据库实例
db = MockDatabase()

# ==================== 博客系统缓存实现 ====================

class BlogCacheSystem:
    """博客系统缓存"""
    
    def __init__(self, redis_client):
        self.r = redis_client
        self.base_ttl = 3600  # 基础过期时间1小时
    
    # ========== 文章缓存 ==========
    
    def get_article(self, article_id, use_cache=True):
        """获取文章（带缓存）"""
        cache_key = f'article:{article_id}'
        
        if use_cache:
            # 先查缓存
            cached = self.r.hgetall(cache_key)
            if cached:
                print(f"✅ 缓存命中: article_id={article_id}")
                # 转换数据类型
                article = {
                    'id': int(cached['id']),
                    'title': cached['title'],
                    'content': cached['content'],
                    'author_id': int(cached['author_id']),
                    'tags': json.loads(cached['tags']),
                    'views': int(cached['views']),
                    'likes': int(cached['likes']),
                    'created_at': float(cached['created_at'])
                }
                return article
        
        # 缓存未命中，查数据库
        print(f"⏳ 查询数据库: article_id={article_id}")
        article = db.get_article(article_id)
        
        if article is None:
            # 防止缓存穿透：缓存空值
            if use_cache:
                self.r.setex(f'article:{article_id}:null', 60, 'NULL')
            return None
        
        # 写入缓存
        if use_cache:
            # 使用随机过期时间防止雪崩
            ttl = self.base_ttl + random.randint(-600, 600)
            self.r.hset(cache_key, mapping={
                'id': str(article['id']),
                'title': article['title'],
                'content': article['content'],
                'author_id': str(article['author_id']),
                'tags': json.dumps(article['tags']),
                'views': str(article['views']),
                'likes': str(article['likes']),
                'created_at': str(article['created_at'])
            })
            self.r.expire(cache_key, ttl)
            print(f"✅ 写入缓存: article_id={article_id}, TTL={ttl}秒")
        
        return article
    
    def update_article(self, article_id, updates):
        """更新文章（同时更新缓存）"""
        article = db.get_article(article_id)
        if article:
            article.update(updates)
            db.articles[article_id] = article
            
            # 更新缓存
            cache_key = f'article:{article_id}'
            if self.r.exists(cache_key):
                for key, value in updates.items():
                    if key == 'tags':
                        self.r.hset(cache_key, 'tags', json.dumps(value))
                    else:
                        self.r.hset(cache_key, str(key), str(value))
                print(f"✅ 更新缓存: article_id={article_id}")
    
    def delete_article(self, article_id):
        """删除文章（同时删除缓存）"""
        if article_id in db.articles:
            del db.articles[article_id]
            self.r.delete(f'article:{article_id}')
            print(f"✅ 删除文章和缓存: article_id={article_id}")
    
    # ========== 用户缓存 ==========
    
    def get_user(self, user_id, use_cache=True):
        """获取用户信息（带缓存）"""
        cache_key = f'user:{user_id}'
        
        if use_cache:
            cached = self.r.hgetall(cache_key)
            if cached:
                print(f"✅ 缓存命中: user_id={user_id}")
                return {
                    'id': int(cached['id']),
                    'username': cached['username'],
                    'email': cached['email'],
                    'avatar': cached['avatar']
                }
        
        # 查询数据库
        print(f"⏳ 查询数据库: user_id={user_id}")
        user = db.get_user(user_id)
        
        if user is None:
            if use_cache:
                self.r.setex(f'user:{user_id}:null', 60, 'NULL')
            return None
        
        # 写入缓存
        if use_cache:
            ttl = self.base_ttl + random.randint(-300, 300)
            self.r.hset(cache_key, mapping={
                'id': str(user['id']),
                'username': user['username'],
                'email': user['email'],
                'avatar': user['avatar']
            })
            self.r.expire(cache_key, ttl)
            print(f"✅ 写入缓存: user_id={user_id}, TTL={ttl}秒")
        
        return user
    
    # ========== 文章列表缓存 ==========
    
    def get_recent_articles(self, limit=10, use_cache=True):
        """获取最近文章列表"""
        cache_key = 'articles:recent'
        
        if use_cache:
            # 从 List 缓存中获取
            cached_ids = self.r.lrange(cache_key, 0, limit - 1)
            if cached_ids:
                print(f"✅ 缓存命中: 最近文章列表")
                articles = []
                for article_id in cached_ids:
                    article = self.get_article(int(article_id), use_cache=True)
                    if article:
                        articles.append(article)
                return articles
        
        # 查询数据库
        print(f"⏳ 查询数据库: 最近文章列表")
        articles = db.get_recent_articles(limit)
        
        # 更新缓存
        if use_cache and articles:
            # 清空旧缓存
            self.r.delete(cache_key)
            # 添加新数据
            article_ids = [str(a['id']) for a in articles]
            self.r.rpush(cache_key, *article_ids)
            self.r.expire(cache_key, 300)  # 列表缓存5分钟
            print(f"✅ 更新列表缓存: {len(articles)} 篇文章")
        
        return articles
    
    # ========== 标签系统 ==========
    
    def get_articles_by_tag(self, tag, use_cache=True):
        """根据标签获取文章"""
        cache_key = f'tag:{tag}:articles'
        
        if use_cache:
            # 从 Set 缓存中获取
            cached_ids = self.r.smembers(cache_key)
            if cached_ids:
                print(f"✅ 缓存命中: tag={tag}")
                articles = []
                for article_id in cached_ids:
                    article = self.get_article(int(article_id), use_cache=True)
                    if article:
                        articles.append(article)
                return articles
        
        # 查询数据库
        print(f"⏳ 查询数据库: tag={tag}")
        articles = db.get_articles_by_tag(tag)
        
        # 更新缓存
        if use_cache and articles:
            article_ids = [str(a['id']) for a in articles]
            self.r.sadd(cache_key, *article_ids)
            self.r.expire(cache_key, 1800)  # 标签缓存30分钟
            print(f"✅ 更新标签缓存: tag={tag}, {len(articles)} 篇文章")
        
        return articles
    
    def add_article_tag(self, article_id, tag):
        """为文章添加标签"""
        article = db.get_article(article_id)
        if article:
            if tag not in article['tags']:
                article['tags'].append(tag)
                db.articles[article_id] = article
                
                # 更新缓存
                cache_key = f'tag:{tag}:articles'
                self.r.sadd(cache_key, str(article_id))
                self.r.expire(cache_key, 1800)
                
                # 更新文章缓存
                article_cache_key = f'article:{article_id}'
                if self.r.exists(article_cache_key):
                    self.r.hset(article_cache_key, 'tags', 
                               json.dumps(article['tags']))
                print(f"✅ 添加标签: article_id={article_id}, tag={tag}")
    
    # ========== 热门文章（Sorted Set） ==========
    
    def get_hot_articles(self, limit=10):
        """获取热门文章（按浏览量）"""
        leaderboard_key = 'articles:hot'
        
        # 从 Sorted Set 获取
        top_articles = self.r.zrevrange(leaderboard_key, 0, limit - 1, 
                                        withscores=True)
        
        if top_articles:
            print(f"✅ 从排行榜获取热门文章")
            articles = []
            for article_id, views in top_articles:
                article = self.get_article(int(article_id), use_cache=True)
                if article:
                    articles.append(article)
            return articles
        
        # 如果排行榜为空，从数据库加载
        print(f"⏳ 初始化热门文章排行榜")
        all_articles = db.articles.values()
        for article in all_articles:
            self.r.zadd(leaderboard_key, 
                       {str(article['id']): article['views']})
        
        # 获取前N名
        top_articles = self.r.zrevrange(leaderboard_key, 0, limit - 1, 
                                        withscores=True)
        articles = []
        for article_id, views in top_articles:
            article = self.get_article(int(article_id), use_cache=True)
            if article:
                articles.append(article)
        
        return articles
    
    def increment_article_views(self, article_id):
        """增加文章浏览量（同时更新排行榜）"""
        views = db.increment_article_views(article_id)
        if views is not None:
            # 更新排行榜
            leaderboard_key = 'articles:hot'
            self.r.zincrby(leaderboard_key, 1, str(article_id))
            
            # 更新文章缓存中的浏览量
            cache_key = f'article:{article_id}'
            if self.r.exists(cache_key):
                self.r.hincrby(cache_key, 'views', 1)
            
            print(f"✅ 增加浏览量: article_id={article_id}, views={views}")
            return views
        return None
    
    # ========== 评论系统（List） ==========
    
    def add_comment(self, article_id, user_id, content):
        """添加评论"""
        comment = {
            'id': int(time.time() * 1000),
            'article_id': article_id,
            'user_id': user_id,
            'content': content,
            'created_at': time.time()
        }
        
        # 添加到 List
        comment_key = f'article:{article_id}:comments'
        self.r.lpush(comment_key, json.dumps(comment))
        self.r.expire(comment_key, 7200)  # 评论缓存2小时
        
        # 限制评论数量（只保留最近100条）
        self.r.ltrim(comment_key, 0, 99)
        
        print(f"✅ 添加评论: article_id={article_id}, user_id={user_id}")
        return comment
    
    def get_comments(self, article_id, limit=20):
        """获取文章评论"""
        comment_key = f'article:{article_id}:comments'
        comments_json = self.r.lrange(comment_key, 0, limit - 1)
        
        comments = []
        for comment_json in comments_json:
            comments.append(json.loads(comment_json))
        
        print(f"✅ 获取评论: article_id={article_id}, {len(comments)} 条")
        return comments
    
    # ========== 缓存统计 ==========
    
    def get_cache_stats(self):
        """获取缓存统计信息"""
        info = self.r.info('stats')
        memory = self.r.info('memory')
        
        stats = {
            'keyspace_hits': info.get('keyspace_hits', 0),
            'keyspace_misses': info.get('keyspace_misses', 0),
            'used_memory_human': memory.get('used_memory_human', '0B'),
            'expired_keys': info.get('expired_keys', 0),
            'evicted_keys': info.get('evicted_keys', 0)
        }
        
        # 计算命中率
        total = stats['keyspace_hits'] + stats['keyspace_misses']
        if total > 0:
            stats['hit_rate'] = stats['keyspace_hits'] / total * 100
        else:
            stats['hit_rate'] = 0
        
        return stats

# ==================== 综合测试 ====================

def exercise_1_complete_blog_system():
    """练习1: 完整的博客系统缓存测试"""
    print_section("练习1: 完整的博客系统缓存测试")
    
    blog = BlogCacheSystem(r)
    
    print("\n--- 1. 获取文章（首次，缓存未命中）---")
    article1 = blog.get_article(1)
    print(f"文章: {article1['title']}")
    
    print("\n--- 2. 再次获取文章（缓存命中）---")
    article1_cached = blog.get_article(1)
    print(f"文章: {article1_cached['title']}")
    
    print("\n--- 3. 获取用户信息 ---")
    user = blog.get_user(article1['author_id'])
    print(f"作者: {user['username']}")
    
    print("\n--- 4. 获取最近文章列表 ---")
    recent = blog.get_recent_articles(5)
    print(f"最近文章数: {len(recent)}")
    for a in recent[:3]:
        print(f"  - {a['title']}")
    
    print("\n--- 5. 根据标签获取文章 ---")
    tag_articles = blog.get_articles_by_tag('标签1')
    print(f"标签 '标签1' 的文章数: {len(tag_articles)}")
    
    print("\n--- 6. 获取热门文章 ---")
    hot_articles = blog.get_hot_articles(5)
    print(f"热门文章 Top 5:")
    for i, a in enumerate(hot_articles, 1):
        print(f"  {i}. {a['title']} (浏览量: {a['views']})")
    
    print("\n--- 7. 增加文章浏览量 ---")
    blog.increment_article_views(1)
    article1_updated = blog.get_article(1)
    print(f"更新后浏览量: {article1_updated['views']}")
    
    print("\n--- 8. 添加评论 ---")
    blog.add_comment(1, 1, '这是一条评论')
    blog.add_comment(1, 2, '这是另一条评论')
    comments = blog.get_comments(1)
    print(f"文章 1 的评论数: {len(comments)}")
    for comment in comments[:2]:
        print(f"  - 用户{comment['user_id']}: {comment['content']}")
    
    print("\n--- 9. 添加标签 ---")
    blog.add_article_tag(1, '新标签')
    article1_tagged = blog.get_article(1)
    print(f"文章 1 的标签: {article1_tagged['tags']}")
    
    print("\n--- 10. 缓存统计 ---")
    stats = blog.get_cache_stats()
    print(f"缓存命中: {stats['keyspace_hits']}")
    print(f"缓存未命中: {stats['keyspace_misses']}")
    print(f"命中率: {stats['hit_rate']:.2f}%")
    print(f"已用内存: {stats['used_memory_human']}")
    
    return True

def exercise_2_cache_penetration_protection():
    """练习2: 缓存穿透防护测试"""
    print_section("练习2: 缓存穿透防护测试")
    
    blog = BlogCacheSystem(r)
    
    print("\n--- 查询不存在的文章（第一次）---")
    article = blog.get_article(9999)
    print(f"结果: {article}")
    
    print("\n--- 再次查询不存在的文章（应该命中空值缓存）---")
    null_key = 'article:9999:null'
    if r.exists(null_key):
        print(f"✅ 空值缓存存在: {null_key}")
        print(f"✅ TTL: {r.ttl(null_key)} 秒")
    else:
        print("⚠️  空值缓存未设置")
    
    return True

def exercise_3_cache_avalanche_protection():
    """练习3: 缓存雪崩防护测试"""
    print_section("练习3: 缓存雪崩防护测试")
    
    blog = BlogCacheSystem(r)
    
    print("\n--- 批量获取文章（测试随机过期时间）---")
    ttls = []
    for i in range(1, 6):
        article = blog.get_article(i)
        ttl = r.ttl(f'article:{i}')
        ttls.append(ttl)
        print(f"文章 {i} TTL: {ttl} 秒")
    
    print(f"\n✅ TTL 范围: {min(ttls)} - {max(ttls)} 秒")
    print(f"✅ TTL 差异: {max(ttls) - min(ttls)} 秒（随机化生效）")
    
    return True

def exercise_4_cache_update_strategy():
    """练习4: 缓存更新策略测试"""
    print_section("练习4: 缓存更新策略测试")
    
    blog = BlogCacheSystem(r)
    
    print("\n--- 1. 先获取文章（建立缓存）---")
    article = blog.get_article(2)
    print(f"原始标题: {article['title']}")
    
    print("\n--- 2. 更新文章（同时更新缓存）---")
    blog.update_article(2, {'title': '更新后的标题'})
    
    print("\n--- 3. 再次获取文章（应该看到更新）---")
    updated_article = blog.get_article(2)
    print(f"更新后标题: {updated_article['title']}")
    
    return True

def exercise_5_performance_comparison():
    """练习5: 性能对比测试"""
    print_section("练习5: 性能对比测试")
    
    blog = BlogCacheSystem(r)
    
    # 清空缓存
    test_keys = r.keys('article:*') + r.keys('user:*')
    if test_keys:
        r.delete(*test_keys)
    
    print("\n--- 无缓存性能测试（10次查询）---")
    start_time = time.time()
    for i in range(1, 11):
        blog.get_article(i, use_cache=False)
    no_cache_time = time.time() - start_time
    print(f"耗时: {no_cache_time:.3f} 秒")
    
    print("\n--- 有缓存性能测试（10次查询）---")
    start_time = time.time()
    for i in range(1, 11):
        blog.get_article(i, use_cache=True)
    cache_time = time.time() - start_time
    print(f"耗时: {cache_time:.3f} 秒")
    
    print(f"\n✅ 性能提升: {(no_cache_time / cache_time):.2f}x")
    print(f"✅ 时间节省: {(no_cache_time - cache_time):.3f} 秒")
    
    return True

def exercise_6_comprehensive_scenario():
    """练习6: 综合场景模拟"""
    print_section("练习6: 综合场景模拟")
    
    blog = BlogCacheSystem(r)
    
    print("\n--- 模拟用户浏览博客的场景 ---")
    
    # 场景1: 用户访问首页，查看最近文章
    print("\n1. 用户访问首页")
    recent = blog.get_recent_articles(5)
    print(f"   显示最近 {len(recent)} 篇文章")
    
    # 场景2: 用户点击文章，查看文章详情
    print("\n2. 用户点击文章 3")
    article = blog.get_article(3)
    author = blog.get_user(article['author_id'])
    print(f"   查看文章: {article['title']}")
    print(f"   作者: {author['username']}")
    
    # 场景3: 增加浏览量
    print("\n3. 增加浏览量")
    blog.increment_article_views(3)
    
    # 场景4: 查看热门文章
    print("\n4. 查看热门文章")
    hot = blog.get_hot_articles(5)
    print(f"   热门文章 Top 5")
    
    # 场景5: 根据标签查找相关文章
    print("\n5. 根据标签查找相关文章")
    tag_articles = blog.get_articles_by_tag(article['tags'][0])
    print(f"   标签 '{article['tags'][0]}' 的文章: {len(tag_articles)} 篇")
    
    # 场景6: 添加评论
    print("\n6. 用户添加评论")
    blog.add_comment(3, 1, '很好的文章！')
    comments = blog.get_comments(3)
    print(f"   文章评论数: {len(comments)}")
    
    # 场景7: 查看缓存统计
    print("\n7. 缓存统计")
    stats = blog.get_cache_stats()
    print(f"   缓存命中率: {stats['hit_rate']:.2f}%")
    print(f"   已用内存: {stats['used_memory_human']}")
    
    return True

def main():
    """主函数"""
    print("\n" + "🚀 " * 20)
    print("Redis 综合练习 - 博客系统缓存实现")
    print("Day 6: 综合运用所有学到的 Redis 知识")
    print("🚀 " * 20)
    
    exercises = [
        exercise_1_complete_blog_system,
        exercise_2_cache_penetration_protection,
        exercise_3_cache_avalanche_protection,
        exercise_4_cache_update_strategy,
        exercise_5_performance_comparison,
        exercise_6_comprehensive_scenario,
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
    total = len(exercises)
    print(f"✅ 通过: {passed}/{total}")
    
    if passed == total:
        print("🎉 恭喜！综合练习完成！")
        print("📝 你完成了:")
        print("   ✅ 完整的博客系统缓存实现")
        print("   ✅ 文章缓存（Hash）")
        print("   ✅ 用户缓存（Hash）")
        print("   ✅ 文章列表缓存（List）")
        print("   ✅ 标签系统（Set）")
        print("   ✅ 热门文章排行榜（Sorted Set）")
        print("   ✅ 评论系统（List）")
        print("   ✅ 缓存穿透防护")
        print("   ✅ 缓存雪崩防护")
        print("   ✅ 缓存更新策略")
        print("   ✅ 性能优化")
        print("\n📝 下一步: 复习与总结（Day 7）")
    else:
        print("⚠️  部分练习未通过，请检查代码")
    
    # 清理测试数据
    print("\n🧹 清理测试数据...")
    test_keys = r.keys('article:*') + r.keys('user:*') + r.keys('tag:*') + \
                r.keys('articles:*')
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

