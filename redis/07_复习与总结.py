#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis 第一周复习与总结
Day 7: 回顾本周内容，完成小测验，记录学习笔记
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

def review_week1_knowledge():
    """回顾第一周知识点"""
    print_section("第一周知识点回顾")
    
    knowledge_points = {
        "Day 1: 基础操作": [
            "✅ Redis 连接和基本命令",
            "✅ 键的基本操作（SET, GET, DEL, EXISTS）",
            "✅ 过期时间操作（EXPIRE, TTL, PERSIST）",
            "✅ 数据库操作（SELECT, DBSIZE）",
            "✅ Pipeline 批量操作",
            "✅ 事务操作（MULTI, EXEC）"
        ],
        "Day 2: String 类型": [
            "✅ String 基本操作（SET, GET, SETNX, GETSET）",
            "✅ 字符串操作（APPEND, STRLEN, GETRANGE, SETRANGE）",
            "✅ 数值操作（INCR, INCRBY, DECR, DECRBY）",
            "✅ 位操作（SETBIT, GETBIT, BITCOUNT）",
            "✅ 缓存系统实现",
            "✅ 计数器实现",
            "✅ 简单分布式锁"
        ],
        "Day 3: Hash 类型": [
            "✅ Hash 基本操作（HSET, HGET, HDEL）",
            "✅ Hash 批量操作（HMSET, HMGET, HGETALL）",
            "✅ Hash 数值操作（HINCRBY, HINCRBYFLOAT）",
            "✅ 用户信息缓存",
            "✅ 购物车系统",
            "✅ Hash vs String 缓存对象对比",
            "✅ Session 存储"
        ],
        "Day 4: List 类型": [
            "✅ List 基本操作（LPUSH, RPUSH, LPOP, RPOP）",
            "✅ List 范围操作（LRANGE, LINDEX, LLEN）",
            "✅ List 修改操作（LSET, LINSERT, LREM, LTRIM）",
            "✅ List 阻塞操作（BLPOP, BRPOP）",
            "✅ 消息队列实现",
            "✅ 最新消息列表",
            "✅ 文章列表分页",
            "✅ 栈和队列的实现"
        ],
        "Day 5: Set 和 Sorted Set": [
            "✅ Set 基本操作（SADD, SMEMBERS, SREM, SPOP）",
            "✅ Set 集合运算（SINTER, SUNION, SDIFF）",
            "✅ 标签系统实现",
            "✅ 关注系统实现",
            "✅ Sorted Set 基本操作（ZADD, ZRANGE, ZSCORE）",
            "✅ Sorted Set 分数操作（ZINCRBY, ZCOUNT）",
            "✅ 排行榜实现",
            "✅ 延时队列实现"
        ],
        "Day 6: 综合练习": [
            "✅ 博客系统缓存完整实现",
            "✅ 综合运用所有数据类型",
            "✅ 缓存穿透、雪崩、击穿防护",
            "✅ 缓存更新策略",
            "✅ 性能优化实践"
        ]
    }
    
    for day, points in knowledge_points.items():
        print(f"\n{day}:")
        for point in points:
            print(f"  {point}")
    
    return True

def quiz_1_basic_operations():
    """测验1: 基础操作"""
    print_section("测验1: 基础操作")
    
    questions = [
        {
            "question": "1. 如何设置一个键值对，并设置5秒后过期？",
            "answer": "使用 SETEX 或 SET with EX: SETEX key 5 value 或 SET key value EX 5"
        },
        {
            "question": "2. TTL 返回 -1 和 -2 分别表示什么？",
            "answer": "-1: 键存在但没有设置过期时间；-2: 键不存在"
        },
        {
            "question": "3. Pipeline 的作用是什么？",
            "answer": "批量执行命令，减少网络往返次数，提高性能"
        }
    ]
    
    print("请回答以下问题（答案在下方）：\n")
    for i, q in enumerate(questions, 1):
        print(f"{q['question']}")
        print(f"   答案: {q['answer']}\n")
    
    return True

def quiz_2_data_types():
    """测验2: 数据类型"""
    print_section("测验2: 数据类型选择")
    
    scenarios = [
        {
            "scenario": "存储用户信息（id, name, age, email）",
            "type": "Hash",
            "reason": "可以部分更新，节省内存和网络"
        },
        {
            "scenario": "实现消息队列",
            "type": "List",
            "reason": "支持阻塞操作（BLPOP/BRPOP），适合队列"
        },
        {
            "scenario": "实现游戏排行榜",
            "type": "Sorted Set",
            "reason": "按分数排序，支持范围查询"
        },
        {
            "scenario": "存储文章标签",
            "type": "Set",
            "reason": "去重，支持集合运算"
        },
        {
            "scenario": "存储简单的计数器",
            "type": "String",
            "reason": "使用 INCR 操作，简单高效"
        }
    ]
    
    print("为以下场景选择合适的数据类型：\n")
    for s in scenarios:
        print(f"场景: {s['scenario']}")
        print(f"  推荐: {s['type']}")
        print(f"  原因: {s['reason']}\n")
    
    return True

def quiz_3_cache_problems():
    """测验3: 缓存问题解决"""
    print_section("测验3: 缓存问题解决方案")
    
    problems = [
        {
            "problem": "缓存穿透",
            "solution": "缓存空值，设置较短过期时间；使用布隆过滤器",
            "example": "查询不存在的用户ID时，缓存 NULL 值"
        },
        {
            "problem": "缓存雪崩",
            "solution": "设置随机过期时间；使用多级缓存；热点数据永不过期",
            "example": "TTL = base_ttl + random(-20%, +20%)"
        },
        {
            "problem": "缓存击穿",
            "solution": "热点数据永不过期；使用分布式锁；异步刷新缓存",
            "example": "热点文章不设置过期时间，后台异步更新"
        }
    ]
    
    print("常见缓存问题及解决方案：\n")
    for p in problems:
        print(f"问题: {p['problem']}")
        print(f"  解决方案: {p['solution']}")
        print(f"  示例: {p['example']}\n")
    
    return True

def practice_exercise():
    """实践练习：综合应用"""
    print_section("实践练习：综合应用")
    
    print("请完成以下任务：\n")
    
    tasks = [
        "1. 实现一个用户缓存系统（使用 Hash）",
        "2. 实现一个文章浏览量计数器（使用 String INCR）",
        "3. 实现一个简单的消息队列（使用 List BLPOP）",
        "4. 实现一个标签系统（使用 Set）",
        "5. 实现一个排行榜（使用 Sorted Set）",
        "6. 实现缓存穿透防护（空值缓存）",
        "7. 实现缓存雪崩防护（随机过期时间）"
    ]
    
    for task in tasks:
        print(f"  {task}")
    
    print("\n💡 提示：可以参考前面几天的练习代码")
    
    return True

def self_assessment():
    """自我评估"""
    print_section("自我评估")
    
    skills = [
        "能够熟练使用 Redis 基本命令",
        "理解 5 种基本数据类型的特点和适用场景",
        "能够选择合适的类型解决实际问题",
        "理解过期策略和内存淘汰策略",
        "能够实现基本的缓存系统",
        "能够解决缓存穿透、雪崩、击穿问题",
        "能够使用 Python 操作 Redis",
        "能够设计和实现完整的缓存方案"
    ]
    
    print("请评估你对以下技能的掌握程度（1-5分）：\n")
    for i, skill in enumerate(skills, 1):
        print(f"{i}. {skill}")
        print("   评分: ___ (1=不会, 2=了解, 3=掌握, 4=熟练, 5=精通)\n")
    
    print("📝 建议：")
    print("  - 如果大部分技能在 3 分以下，建议重新学习相关内容")
    print("  - 如果大部分技能在 4 分以上，可以进入第二周学习")
    print("  - 记录薄弱环节，重点复习")
    
    return True

def learning_notes_template():
    """学习笔记模板"""
    print_section("学习笔记模板")
    
    template = """
# Redis 第一周学习笔记

## 学习时间
- 开始日期: ___________
- 结束日期: ___________
- 总学习时间: ___________

## 学习内容总结

### Day 1: 基础操作
- 重点内容: 
- 难点: 
- 收获: 

### Day 2: String 类型
- 重点内容: 
- 难点: 
- 收获: 

### Day 3: Hash 类型
- 重点内容: 
- 难点: 
- 收获: 

### Day 4: List 类型
- 重点内容: 
- 难点: 
- 收获: 

### Day 5: Set 和 Sorted Set
- 重点内容: 
- 难点: 
- 收获: 

### Day 6: 综合练习
- 重点内容: 
- 难点: 
- 收获: 

## 遇到的问题

1. 问题: 
   解决方案: 

2. 问题: 
   解决方案: 

## 实践项目

项目名称: 
项目描述: 
使用的 Redis 功能: 
遇到的问题: 
解决方案: 

## 下一步计划

- [ ] 复习薄弱环节
- [ ] 完成实践项目
- [ ] 进入第二周学习
- [ ] 其他: 

## 学习心得

（记录你的学习心得和感悟）
"""
    
    print(template)
    print("\n💡 提示：将以上模板保存到文件，填写你的学习笔记")
    
    return True

def knowledge_map():
    """知识图谱"""
    print_section("Redis 知识图谱")
    
    print("""
    Redis 知识体系
    ├── 基础操作
    │   ├── 连接和配置
    │   ├── 键操作
    │   ├── 过期时间
    │   └── Pipeline 和事务
    │
    ├── 数据类型
    │   ├── String（字符串）
    │   │   ├── 基本操作
    │   │   ├── 数值操作
    │   │   └── 位操作
    │   ├── Hash（哈希）
    │   │   ├── 字段操作
    │   │   └── 批量操作
    │   ├── List（列表）
    │   │   ├── 基本操作
    │   │   ├── 阻塞操作
    │   │   └── 栈和队列
    │   ├── Set（集合）
    │   │   ├── 基本操作
    │   │   └── 集合运算
    │   └── Sorted Set（有序集合）
    │       ├── 基本操作
    │       ├── 分数操作
    │       └── 范围查询
    │
    ├── 缓存机制
    │   ├── TTL 过期
    │   ├── 过期删除策略
    │   │   ├── 惰性删除
    │   │   └── 定期删除
    │   └── 内存淘汰策略
    │
    ├── 缓存问题
    │   ├── 缓存穿透
    │   ├── 缓存雪崩
    │   └── 缓存击穿
    │
    └── 实际应用
        ├── 缓存系统
        ├── 计数器
        ├── 消息队列
        ├── 排行榜
        └── 标签系统
    """)
    
    return True

def next_steps():
    """下一步学习计划"""
    print_section("下一步学习计划")
    
    print("""
第二周学习内容：

Day 8-9: 持久化机制
  - RDB 持久化配置和测试
  - AOF 持久化配置和测试
  - 混合持久化
  - 持久化恢复测试

Day 10-11: 主从复制
  - 配置主从复制
  - 测试数据同步
  - 故障切换测试
  - 读写分离

Day 12-13: 实际应用场景
  - 分布式锁实现
  - 缓存系统优化
  - 性能调优
  - 监控和运维

Day 14: 性能优化
  - Pipeline 优化
  - 连接池配置
  - 内存优化
  - 性能测试

学习建议：
  1. 完成第一周所有练习
  2. 理解每个知识点的原理
  3. 能够独立实现缓存系统
  4. 记录学习笔记和问题
  5. 准备进入第二周学习
    """)
    
    return True

def final_summary():
    """最终总结"""
    print_section("第一周学习总结")
    
    print("""
🎉 恭喜完成第一周学习！

本周你学会了：
  ✅ Redis 基础操作和命令
  ✅ 5 种基本数据类型的深入使用
  ✅ 缓存失效机制和策略
  ✅ 常见缓存问题的解决方案
  ✅ 完整的缓存系统实现

关键收获：
  📚 理解了 Redis 的核心概念和原理
  💻 掌握了 Python 操作 Redis 的方法
  🎯 能够选择合适的类型解决实际问题
  🛡️ 能够解决常见的缓存问题
  🚀 能够设计和实现完整的缓存方案

下一步：
  📖 复习薄弱环节
  💡 完成实践项目
  🎓 准备进入第二周学习（持久化、主从复制等）

继续加油！💪
    """)
    
    return True

def main():
    """主函数"""
    print("\n" + "🎓 " * 20)
    print("Redis 第一周复习与总结")
    print("Day 7: 回顾本周内容，完成小测验，记录学习笔记")
    print("🎓 " * 20)
    
    exercises = [
        review_week1_knowledge,
        quiz_1_basic_operations,
        quiz_2_data_types,
        quiz_3_cache_problems,
        practice_exercise,
        self_assessment,
        learning_notes_template,
        knowledge_map,
        next_steps,
        final_summary,
    ]
    
    results = []
    for exercise in exercises:
        try:
            result = exercise()
            results.append(result)
            time.sleep(0.5)  # 稍微停顿，方便阅读
        except Exception as e:
            print(f"❌ 练习执行失败: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    # 总结
    print_section("复习完成")
    passed = sum(results)
    total = len(exercises)
    print(f"✅ 完成: {passed}/{total}")
    
    print("\n📝 建议：")
    print("  1. 完成自我评估，找出薄弱环节")
    print("  2. 填写学习笔记模板")
    print("  3. 完成实践练习")
    print("  4. 复习不理解的知识点")
    print("  5. 准备进入第二周学习")
    
    print("\n🎉 第一周学习完成！继续加油！")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  复习被用户中断")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()




