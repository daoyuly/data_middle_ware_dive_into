#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis 环境检查脚本
用于检查 Redis 是否安装并可以正常连接
"""

import sys

def check_redis():
    """检查 Redis 连接"""
    try:
        import redis
        print("✅ Redis Python 客户端已安装")
    except ImportError:
        print("❌ Redis Python 客户端未安装")
        print("请运行: pip install redis")
        return False
    
    try:
        # 尝试连接 Redis
        r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        r.ping()
        print("✅ Redis 服务连接成功")
        
        # 获取 Redis 信息
        info = r.info()
        print(f"✅ Redis 版本: {info.get('redis_version', 'unknown')}")
        print(f"✅ 运行模式: {info.get('redis_mode', 'unknown')}")
        print(f"✅ 已用内存: {info.get('used_memory_human', 'unknown')}")
        
        # 测试基本操作
        r.set('test_key', 'test_value')
        value = r.get('test_key')
        if value == 'test_value':
            print("✅ Redis 读写操作正常")
            r.delete('test_key')
        else:
            print("❌ Redis 读写操作异常")
            return False
        
        print("\n🎉 Redis 环境检查通过！可以开始学习了！")
        return True
        
    except redis.ConnectionError:
        print("❌ 无法连接到 Redis 服务")
        print("请确保 Redis 服务已启动:")
        print("  macOS: brew services start redis")
        print("  Linux: sudo systemctl start redis")
        print("  或运行: redis-server")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False

if __name__ == '__main__':
    print("=" * 50)
    print("Redis 环境检查")
    print("=" * 50)
    success = check_redis()
    print("=" * 50)
    sys.exit(0 if success else 1)

