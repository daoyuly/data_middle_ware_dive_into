# Doris快速入门指南

> 针对面试中Doris使用经验不足的快速入门指南

## 📋 目录

1. [Doris简介](#doris简介)
2. [核心架构](#核心架构)
3. [数据模型](#数据模型)
4. [快速开始](#快速开始)
5. [实践示例](#实践示例)
6. [查询优化](#查询优化)

---

## Doris简介

### 什么是Apache Doris？

Apache Doris（原百度Palo）是一个现代化的MPP（Massively Parallel Processing）分析型数据库，主要用于**OLAP（Online Analytical Processing）**场景。

### 核心特性

- **高性能**：列式存储，向量化执行引擎
- **易用性**：兼容MySQL协议，SQL语法友好
- **高可用**：多副本机制，自动故障恢复
- **实时性**：支持实时数据导入和查询
- **可扩展**：支持水平扩展

### 适用场景

✅ **适合：**
- 实时数据分析
- 数据仓库
- 报表分析
- 用户行为分析
- 广告数据分析

❌ **不适合：**
- 高并发事务处理（OLTP）
- 频繁更新的场景

---

## 核心架构

### 组件说明

#### FE（Frontend）

**职责：**
- 元数据管理（表结构、分区信息等）
- 查询规划（Query Planning）
- 集群管理
- 用户权限管理

**特点：**
- 高可用：通常部署多个FE（1个Leader + 多个Follower）
- 无状态：FE不存储数据，只管理元数据

#### BE（Backend）

**职责：**
- 数据存储
- 查询执行（Query Execution）
- 数据导入
- 数据压缩

**特点：**
- 有状态：BE存储实际数据
- 可扩展：可以水平添加BE节点

### 架构图

```
                    ┌─────────┐
                    │   FE    │ (Leader)
                    │ (元数据) │
                    └────┬────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
    ┌───▼───┐        ┌───▼───┐        ┌───▼───┐
    │  BE1  │        │  BE2  │        │  BE3  │
    │(数据) │        │(数据) │        │(数据) │
    └───────┘        └───────┘        └───────┘
```

---

## 数据模型

### 三种数据模型

#### 1. Aggregate模型（聚合模型）

**适用场景：**
- 需要预聚合的场景
- 报表统计
- 数据汇总

**特点：**
- 相同Key的数据会自动聚合
- 支持SUM、MAX、MIN、REPLACE等聚合函数

**示例：**
```sql
CREATE TABLE sales_agg
(
    date DATE,
    product_id INT,
    city VARCHAR(20),
    sales_amount BIGINT SUM,  -- 聚合函数
    order_count BIGINT SUM
)
AGGREGATE KEY(date, product_id, city)
DISTRIBUTED BY HASH(product_id) BUCKETS 10;
```

**数据示例：**
```
原始数据：
date       | product_id | city | sales_amount | order_count
2024-01-01 | 1001       | 北京 | 1000        | 5
2024-01-01 | 1001       | 北京 | 500         | 2

存储后（自动聚合）：
date       | product_id | city | sales_amount | order_count
2024-01-01 | 1001       | 北京 | 1500        | 7
```

#### 2. Unique模型（唯一模型）

**适用场景：**
- 需要保证Key唯一性
- 主键表
- 维度表

**特点：**
- 相同Key只保留最新数据（REPLACE）
- 类似MySQL的ON DUPLICATE KEY UPDATE

**示例：**
```sql
CREATE TABLE user_info
(
    user_id BIGINT,
    user_name VARCHAR(50),
    email VARCHAR(100),
    update_time DATETIME REPLACE
)
UNIQUE KEY(user_id)
DISTRIBUTED BY HASH(user_id) BUCKETS 10;
```

#### 3. Duplicate模型（明细模型）

**适用场景：**
- 需要保留所有明细数据
- 日志数据
- 交易流水

**特点：**
- 不进行聚合，保留所有数据
- 适合明细查询

**示例：**
```sql
CREATE TABLE order_detail
(
    order_id BIGINT,
    user_id BIGINT,
    product_id INT,
    order_time DATETIME,
    amount DECIMAL(10,2)
)
DUPLICATE KEY(order_id, user_id)
DISTRIBUTED BY HASH(order_id) BUCKETS 10;
```

### 模型选择建议

| 场景 | 推荐模型 | 原因 |
|------|---------|------|
| 报表统计 | Aggregate | 预聚合，查询快 |
| 用户信息表 | Unique | 保证唯一性 |
| 订单明细 | Duplicate | 保留所有明细 |
| 日志数据 | Duplicate | 不聚合，完整保留 |

---

## 快速开始

### 1. 安装Doris

#### 使用Docker（推荐用于学习）

```bash
# 拉取Docker镜像
docker pull apache/doris:latest

# 启动FE
docker run -d \
  --name doris-fe \
  -p 8030:8030 \
  -p 9020:9020 \
  apache/doris:latest

# 启动BE
docker run -d \
  --name doris-be \
  --network container:doris-fe \
  apache/doris:latest
```

#### 或使用编译安装

参考：[Doris官方安装文档](https://doris.apache.org/docs/dev/install/install-deploy)

### 2. 连接Doris

```python
# 使用MySQL客户端连接（Doris兼容MySQL协议）
import pymysql

conn = pymysql.connect(
    host='localhost',
    port=9030,  # FE的查询端口
    user='root',
    password='',
    database='default_cluster:db_name'
)

cursor = conn.cursor()
```

### 3. 创建数据库和表

```sql
-- 创建数据库
CREATE DATABASE IF NOT EXISTS test_db;

USE test_db;

-- 创建表（Aggregate模型）
CREATE TABLE IF NOT EXISTS sales
(
    date DATE,
    product_id INT,
    city VARCHAR(20),
    sales_amount BIGINT SUM,
    order_count BIGINT SUM
)
AGGREGATE KEY(date, product_id, city)
PARTITION BY RANGE(date)
(
    PARTITION p202401 VALUES [('2024-01-01'), ('2024-02-01')),
    PARTITION p202402 VALUES [('2024-02-01'), ('2024-03-01'))
)
DISTRIBUTED BY HASH(product_id) BUCKETS 10
PROPERTIES (
    "replication_num" = "1"
);
```

---

## 实践示例

### 1. 数据导入

#### Stream Load（实时导入）

```python
import requests
import json

# Stream Load API
url = "http://localhost:8030/api/test_db/sales/_stream_load"
headers = {
    "Authorization": "Basic cm9vdDo=",  # base64编码的username:password
    "Content-Type": "text/plain",
    "format": "csv",
    "column_separator": ","
}

# CSV数据
data = """2024-01-01,1001,北京,1000,5
2024-01-01,1002,上海,2000,10
2024-01-02,1001,北京,1500,8"""

response = requests.put(url, headers=headers, data=data)
print(response.json())
```

#### Broker Load（批量导入）

```sql
LOAD LABEL test_db.label_20240101
(
    DATA INFILE("hdfs://namenode:9000/path/to/data.csv")
    INTO TABLE sales
    COLUMNS TERMINATED BY ","
    (date, product_id, city, sales_amount, order_count)
)
WITH RESOURCE "broker_name"
PROPERTIES (
    "timeout" = "3600"
);
```

### 2. 数据查询

```python
import pymysql

conn = pymysql.connect(
    host='localhost',
    port=9030,
    user='root',
    password='',
    database='test_db'
)

cursor = conn.cursor()

# 查询示例
sql = """
SELECT 
    date,
    city,
    SUM(sales_amount) as total_sales,
    SUM(order_count) as total_orders
FROM sales
WHERE date >= '2024-01-01'
GROUP BY date, city
ORDER BY total_sales DESC
LIMIT 10
"""

cursor.execute(sql)
results = cursor.fetchall()

for row in results:
    print(row)

cursor.close()
conn.close()
```

### 3. 完整示例：用户行为分析

```python
"""
Doris用户行为分析示例
"""
import pymysql
import requests
from datetime import datetime, timedelta

class DorisUserAnalysis:
    def __init__(self, host='localhost', port=9030, user='root', password='', db='test_db'):
        self.conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db
        )
        self.db = db
    
    def create_table(self):
        """创建用户行为表"""
        cursor = self.conn.cursor()
        
        sql = """
        CREATE TABLE IF NOT EXISTS user_behavior
        (
            user_id BIGINT,
            item_id BIGINT,
            behavior_type VARCHAR(20),
            behavior_time DATETIME,
            city VARCHAR(50),
            device VARCHAR(50)
        )
        DUPLICATE KEY(user_id, item_id, behavior_time)
        PARTITION BY RANGE(behavior_time)
        (
            PARTITION p202401 VALUES [('2024-01-01'), ('2024-02-01')),
            PARTITION p202402 VALUES [('2024-02-01'), ('2024-03-01'))
        )
        DISTRIBUTED BY HASH(user_id) BUCKETS 10
        PROPERTIES (
            "replication_num" = "1"
        )
        """
        
        cursor.execute(sql)
        self.conn.commit()
        print("表创建成功")
    
    def import_data(self, data):
        """导入数据（Stream Load）"""
        url = f"http://localhost:8030/api/{self.db}/user_behavior/_stream_load"
        headers = {
            "Authorization": "Basic cm9vdDo=",
            "Content-Type": "text/plain",
            "format": "csv",
            "column_separator": ","
        }
        
        response = requests.put(url, headers=headers, data=data)
        result = response.json()
        
        if result.get('Status') == 'Success':
            print("数据导入成功")
        else:
            print(f"数据导入失败: {result}")
    
    def analyze_user_behavior(self, start_date, end_date):
        """分析用户行为"""
        cursor = self.conn.cursor()
        
        sql = """
        SELECT 
            behavior_type,
            city,
            COUNT(*) as behavior_count,
            COUNT(DISTINCT user_id) as user_count
        FROM user_behavior
        WHERE behavior_time >= %s AND behavior_time < %s
        GROUP BY behavior_type, city
        ORDER BY behavior_count DESC
        """
        
        cursor.execute(sql, (start_date, end_date))
        results = cursor.fetchall()
        
        print(f"\n用户行为分析 ({start_date} 至 {end_date}):")
        print("-" * 60)
        for row in results:
            print(f"行为类型: {row[0]}, 城市: {row[1]}, "
                  f"行为次数: {row[2]}, 用户数: {row[3]}")
        
        return results
    
    def get_top_items(self, limit=10):
        """获取热门商品"""
        cursor = self.conn.cursor()
        
        sql = """
        SELECT 
            item_id,
            COUNT(*) as view_count,
            COUNT(DISTINCT user_id) as user_count
        FROM user_behavior
        WHERE behavior_type = 'view'
        GROUP BY item_id
        ORDER BY view_count DESC
        LIMIT %s
        """
        
        cursor.execute(sql, (limit,))
        results = cursor.fetchall()
        
        print(f"\n热门商品 Top {limit}:")
        print("-" * 60)
        for row in results:
            print(f"商品ID: {row[0]}, 浏览次数: {row[1]}, 浏览用户数: {row[2]}")
        
        return results
    
    def close(self):
        """关闭连接"""
        self.conn.close()

# 使用示例
if __name__ == "__main__":
    analyzer = DorisUserAnalysis()
    
    # 创建表
    analyzer.create_table()
    
    # 导入示例数据
    sample_data = """1001,2001,view,2024-01-01 10:00:00,北京,手机
1001,2002,view,2024-01-01 10:05:00,北京,手机
1002,2001,view,2024-01-01 11:00:00,上海,电脑
1001,2001,cart,2024-01-01 10:10:00,北京,手机"""
    
    analyzer.import_data(sample_data)
    
    # 分析
    analyzer.analyze_user_behavior('2024-01-01', '2024-02-01')
    analyzer.get_top_items(10)
    
    analyzer.close()
```

---

## 查询优化

### 1. 分区设计

**原则：**
- 按时间分区（常用）
- 分区粒度要合适（不要过细或过粗）
- 查询时尽量使用分区字段过滤

**示例：**
```sql
-- 按月分区
PARTITION BY RANGE(date)
(
    PARTITION p202401 VALUES [('2024-01-01'), ('2024-02-01')),
    PARTITION p202402 VALUES [('2024-02-01'), ('2024-03-01'))
)

-- 查询时使用分区字段
SELECT * FROM sales WHERE date >= '2024-01-01' AND date < '2024-02-01';
```

### 2. 分桶设计

**原则：**
- 选择高基数字段（如user_id、order_id）
- 分桶数建议为BE节点数的2-10倍
- 避免数据倾斜

**示例：**
```sql
-- 按user_id分桶
DISTRIBUTED BY HASH(user_id) BUCKETS 10
```

### 3. 索引使用

**Bloom Filter索引：**
```sql
-- 在city字段上创建Bloom Filter索引
ALTER TABLE sales SET ("bloom_filter_columns" = "city");
```

**Bitmap索引：**
```sql
-- 在低基数字段上创建Bitmap索引
ALTER TABLE sales SET ("bitmap_columns" = "city,product_id");
```

### 4. 物化视图

**创建物化视图：**
```sql
CREATE MATERIALIZED VIEW mv_sales_city AS
SELECT 
    date,
    city,
    SUM(sales_amount) as total_sales
FROM sales
GROUP BY date, city;
```

**查询时会自动使用物化视图：**
```sql
-- 这个查询会自动使用物化视图
SELECT date, city, total_sales 
FROM sales 
WHERE date = '2024-01-01';
```

---

## 总结

### 关键要点

1. **Doris是OLAP数据库**，适合分析场景，不适合事务处理
2. **三种数据模型**：Aggregate（聚合）、Unique（唯一）、Duplicate（明细）
3. **核心组件**：FE（元数据管理）、BE（数据存储和查询）
4. **查询优化**：合理设计分区、分桶，使用索引和物化视图

### 面试回答建议

当面试官问到"Doris原理"时，可以这样回答：

> "Doris是Apache开源的MPP分析型数据库，主要用于OLAP场景。
> 
> **架构方面**：
> - FE（Frontend）负责元数据管理和查询规划
> - BE（Backend）负责数据存储和查询执行
> - 采用列式存储，支持向量化执行，查询性能高
> 
> **数据模型**：
> - Aggregate模型：适合预聚合场景，相同Key自动聚合
> - Unique模型：保证Key唯一性，适合维度表
> - Duplicate模型：保留所有明细，适合日志数据
> 
> **优化方面**：
> - 按时间分区，查询时使用分区字段过滤
> - 按高基数字段分桶，提高并行度
> - 使用Bloom Filter和Bitmap索引加速查询
> - 物化视图预计算，加速聚合查询"

---

**参考资源：**
- [Apache Doris官方文档](https://doris.apache.org/docs/dev/get-starting/get-starting)
- [Doris架构设计](https://doris.apache.org/docs/dev/design/architecture-design)
- [Doris数据模型](https://doris.apache.org/docs/dev/data-table/data-model)

