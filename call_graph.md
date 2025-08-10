# Django 数据分析项目调用图

## 📊 整体调用关系图

```mermaid
graph TD
    %% 启动入口
    A[start.sh] --> B[manage.py]
    B --> C[analytics_demo/wsgi.py]
    C --> D[analytics_demo/settings.py]
    
    %% URL路由层
    D --> E[analytics_demo/urls.py]
    E --> F[analytics/urls.py]
    F --> G[analytics/views.py]
    
    %% 数据层
    G --> H[analytics/serializers.py]
    G --> I[analytics/models.py]
    H --> I
    
    %% 管理界面
    D --> J[analytics/admin.py]
    J --> I
    
    %% 数据库
    I --> K[db.sqlite3]
    
    %% 模板和静态文件
    G --> L[analytics/templates/]
    D --> M[static/]
    
    %% 样式定义
    A[启动脚本] --> B[管理脚本]
    B --> C[WSGI应用]
    C --> D[项目设置]
    D --> E[主URL配置]
    E --> F[应用URL配置]
    F --> G[视图层]
    G --> H[序列化器]
    G --> I[数据模型]
    H --> I
    D --> J[管理界面]
    J --> I
    I --> K[数据库]
    G --> L[模板文件]
    D --> M[静态文件]
```

## 🔄 详细调用关系

### 1. **启动流程调用链**

```
start.sh
    ↓
manage.py (Django管理脚本)
    ↓
analytics_demo/wsgi.py (WSGI应用入口)
    ↓
analytics_demo/settings.py (项目配置)
    ↓
analytics_demo/urls.py (主URL路由)
    ↓
analytics/urls.py (应用URL路由)
    ↓
analytics/views.py (视图处理)
    ↓
analytics/models.py (数据模型)
    ↓
db.sqlite3 (数据库)
```

### 2. **HTTP请求处理流程**

```
浏览器请求
    ↓
analytics_demo/urls.py (主路由)
    ↓
analytics/urls.py (应用路由)
    ↓
analytics/views.py (视图函数/类)
    ↓
analytics/serializers.py (数据序列化)
    ↓
analytics/models.py (数据查询)
    ↓
db.sqlite3 (数据库操作)
    ↓
返回JSON/HTML响应
```

### 3. **管理界面调用链**

```
Django Admin
    ↓
analytics_demo/urls.py (admin路由)
    ↓
analytics/admin.py (管理界面配置)
    ↓
analytics/models.py (数据模型)
    ↓
db.sqlite3 (数据库)
```

## 📁 文件依赖关系详解

### **核心配置文件**

#### `analytics_demo/settings.py`
**被调用者:**
- `analytics_demo/wsgi.py` - 导入设置
- `analytics_demo/urls.py` - 静态文件配置
- `manage.py` - 项目配置

**调用者:**
- 无（配置文件的顶层）

#### `analytics_demo/urls.py`
**被调用者:**
- `analytics_demo/wsgi.py` - URL配置入口
- `analytics_demo/settings.py` - 静态文件配置

**调用者:**
- `analytics/urls.py` - 包含应用URL

### **应用层文件**

#### `analytics/urls.py`
**被调用者:**
- `analytics_demo/urls.py` - 主URL包含

**调用者:**
- `analytics/views.py` - 路由到视图

#### `analytics/views.py`
**被调用者:**
- `analytics/urls.py` - URL路由调用
- `analytics/serializers.py` - 数据序列化
- `analytics/models.py` - 数据查询

**调用者:**
- `analytics/templates/` - 渲染模板
- `db.sqlite3` - 数据库操作

#### `analytics/serializers.py`
**被调用者:**
- `analytics/views.py` - 视图序列化数据

**调用者:**
- `analytics/models.py` - 序列化模型数据

#### `analytics/models.py`
**被调用者:**
- `analytics/views.py` - 视图查询数据
- `analytics/serializers.py` - 序列化器使用模型
- `analytics/admin.py` - 管理界面使用模型

**调用者:**
- `db.sqlite3` - 数据库操作

#### `analytics/admin.py`
**被调用者:**
- `analytics_demo/settings.py` - 注册到Django Admin

**调用者:**
- `analytics/models.py` - 管理模型数据

### **启动和部署文件**

#### `start.sh`
**被调用者:**
- `manage.py` - 启动Django服务器

**调用者:**
- 无（启动脚本的顶层）

#### `manage.py`
**被调用者:**
- `start.sh` - 启动脚本调用

**调用者:**
- `analytics_demo/settings.py` - 导入项目设置
- `analytics_demo/wsgi.py` - WSGI应用

## 🔗 数据流向图

```
用户请求
    ↓
URL路由 (analytics_demo/urls.py → analytics/urls.py)
    ↓
视图处理 (analytics/views.py)
    ↓
数据序列化 (analytics/serializers.py)
    ↓
模型查询 (analytics/models.py)
    ↓
数据库操作 (db.sqlite3)
    ↓
返回响应 (JSON/HTML)
```

## 📊 API调用关系

### **REST API调用链**
```
/api/categories/ → CategoryViewSet → CategorySerializer → Category模型
/api/products/ → ProductViewSet → ProductSerializer → Product模型
/api/customers/ → CustomerViewSet → CustomerSerializer → Customer模型
/api/orders/ → OrderViewSet → OrderSerializer → Order模型
```

### **分析API调用链**
```
/api/analytics/sales/ → sales_analytics视图 → 聚合查询 → 多个模型
/api/analytics/customers/ → customer_analytics视图 → Customer模型
/api/analytics/products/ → product_analytics视图 → Product模型
/api/analytics/categories/ → category_analytics视图 → Category模型
```

### **图表API调用链**
```
/api/charts/revenue/ → revenue_chart视图 → matplotlib → 时间序列数据
/api/charts/category-pie/ → category_pie_chart视图 → matplotlib → 分类数据
```

## 🎯 关键依赖点

1. **数据模型依赖**: 所有视图和序列化器都依赖 `analytics/models.py`
2. **URL路由依赖**: 所有API端点都通过 `analytics/urls.py` 路由
3. **序列化器依赖**: 所有REST API都使用 `analytics/serializers.py`
4. **管理界面依赖**: Django Admin通过 `analytics/admin.py` 管理数据
5. **数据库依赖**: 所有数据操作最终都指向 `db.sqlite3`

## 🔄 循环依赖检查

✅ **无循环依赖**: 项目结构清晰，依赖关系单向流动
- 配置文件 → 应用文件 → 数据模型 → 数据库
- 视图层 → 序列化器 → 模型层
- URL路由 → 视图层 → 数据层
