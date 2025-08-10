# Django 项目调用关系图 (ASCII格式)

## 🚀 启动流程调用链

```
start.sh
    │
    └── manage.py
        │
        └── analytics_demo/wsgi.py
            │
            └── analytics_demo/settings.py
                │
                └── analytics_demo/urls.py
                    │
                    └── analytics/urls.py
                        │
                        └── analytics/views.py
                            │
                            ├── analytics/serializers.py
                            │   │
                            │   └── analytics/models.py
                            │       │
                            │       └── db.sqlite3
                            │
                            └── analytics/models.py
                                │
                                └── db.sqlite3
```

## 🌐 HTTP请求处理流程

```
浏览器请求
    │
    ▼
analytics_demo/urls.py (主路由)
    │
    ▼
analytics/urls.py (应用路由)
    │
    ▼
analytics/views.py (视图处理)
    │
    ├── analytics/serializers.py (数据序列化)
    │   │
    │   └── analytics/models.py (数据模型)
    │       │
    │       └── db.sqlite3 (数据库)
    │
    └── analytics/models.py (直接查询)
        │
        └── db.sqlite3 (数据库)
            │
            ▼
返回JSON/HTML响应
```

## 🎛️ Django Admin调用链

```
Django Admin界面
    │
    ▼
analytics_demo/urls.py (admin路由)
    │
    ▼
analytics/admin.py (管理界面配置)
    │
    ▼
analytics/models.py (数据模型)
    │
    ▼
db.sqlite3 (数据库)
```

## 📊 详细文件依赖关系

### 配置文件层
```
analytics_demo/settings.py
    │
    ├── analytics_demo/wsgi.py (导入设置)
    ├── analytics_demo/urls.py (静态文件配置)
    └── manage.py (项目配置)
```

### URL路由层
```
analytics_demo/urls.py
    │
    ├── analytics/urls.py (包含应用URL)
    └── admin.site.urls (管理后台)
```

### 应用层
```
analytics/urls.py
    │
    └── analytics/views.py (路由到视图)
        │
        ├── analytics/serializers.py (序列化数据)
        │   │
        │   └── analytics/models.py (模型数据)
        │
        ├── analytics/models.py (直接查询)
        │
        └── analytics/templates/ (渲染模板)
```

### 数据层
```
analytics/models.py
    │
    ├── analytics/views.py (视图查询)
    ├── analytics/serializers.py (序列化器)
    ├── analytics/admin.py (管理界面)
    └── db.sqlite3 (数据库操作)
```

## 🔄 API调用关系图

### REST API调用链
```
/api/categories/
    │
    ▼
CategoryViewSet (analytics/views.py)
    │
    ▼
CategorySerializer (analytics/serializers.py)
    │
    ▼
Category模型 (analytics/models.py)
    │
    ▼
db.sqlite3
```

### 分析API调用链
```
/api/analytics/sales/
    │
    ▼
sales_analytics视图 (analytics/views.py)
    │
    ▼
聚合查询 (Order, OrderItem, Customer模型)
    │
    ▼
db.sqlite3
```

### 图表API调用链
```
/api/charts/revenue/
    │
    ▼
revenue_chart视图 (analytics/views.py)
    │
    ▼
matplotlib/seaborn (图表生成)
    │
    ▼
时间序列数据 (Order模型)
    │
    ▼
db.sqlite3
```

## 🎯 关键依赖节点

```
analytics/models.py (核心数据层)
    │
    ├── analytics/views.py (视图层)
    ├── analytics/serializers.py (序列化层)
    ├── analytics/admin.py (管理层)
    └── db.sqlite3 (数据存储)
```

## 📈 数据流向图

```
用户请求
    │
    ▼
URL路由 (analytics_demo/urls.py → analytics/urls.py)
    │
    ▼
视图处理 (analytics/views.py)
    │
    ├── 数据序列化 (analytics/serializers.py)
    │   │
    │   └── 模型查询 (analytics/models.py)
    │
    ├── 直接查询 (analytics/models.py)
    │
    └── 模板渲染 (analytics/templates/)
    │
    ▼
数据库操作 (db.sqlite3)
    │
    ▼
返回响应 (JSON/HTML)
```

## 🔍 循环依赖检查

✅ **项目结构健康**: 无循环依赖

```
配置文件层
    │
    ▼
应用层
    │
    ▼
数据层
    │
    ▼
数据库层
```

## 📋 文件职责总结

| 文件 | 职责 | 被调用者 | 调用者 |
|------|------|----------|--------|
| `start.sh` | 启动脚本 | `manage.py` | 无 |
| `manage.py` | Django管理 | `analytics_demo/settings.py` | `start.sh` |
| `analytics_demo/settings.py` | 项目配置 | 多个文件 | `manage.py` |
| `analytics_demo/urls.py` | 主路由 | `analytics/urls.py` | `settings.py` |
| `analytics/urls.py` | 应用路由 | `analytics/views.py` | `analytics_demo/urls.py` |
| `analytics/views.py` | 视图处理 | `analytics/models.py`, `analytics/serializers.py` | `analytics/urls.py` |
| `analytics/serializers.py` | 数据序列化 | `analytics/models.py` | `analytics/views.py` |
| `analytics/models.py` | 数据模型 | `db.sqlite3` | `analytics/views.py`, `analytics/serializers.py`, `analytics/admin.py` |
| `analytics/admin.py` | 管理界面 | `analytics/models.py` | `settings.py` |
| `db.sqlite3` | 数据库 | 无 | `analytics/models.py` |
