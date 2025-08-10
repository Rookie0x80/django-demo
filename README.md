# Django 数据分析演示项目

一个全面展示Django各种特性的数据分析后端项目，包含完整的数据模型、REST API、管理界面和数据可视化功能。

## 🚀 项目特色

### 核心功能
- **📊 数据分析仪表板** - 现代化的Web界面，实时数据可视化
- **🎛️ Django Admin** - 深度定制的管理界面
- **🌐 REST API** - 完整的RESTful API接口
- **📈 数据可视化** - 集成Chart.js的动态图表

### 展示的Django特性
1. **模型和数据库**
   - 复杂的模型关系（一对一、一对多、多对多）
   - 聚合查询和复杂SQL
   - 数据库索引优化
   - 自定义模型方法和属性

2. **Django Admin**
   - 自定义管理界面
   - 内联编辑和批量操作
   - 自定义列表显示和过滤器
   - 数据可视化集成

3. **REST API**
   - Django REST Framework
   - 序列化器和视图集
   - 自定义API端点
   - 分页和过滤

4. **高级功能**
   - 自定义管理命令
   - 数据导入/导出
   - 前端模板集成
   - 静态文件处理

## 📦 数据模型

项目包含以下核心模型：
- **Category** - 产品分类
- **Product** - 产品信息
- **Customer** - 客户信息
- **Order** - 订单管理
- **OrderItem** - 订单项目
- **UserActivity** - 用户行为追踪
- **SalesMetrics** - 销售指标统计

## 🛠️ 安装和运行

### 1. 安装依赖
```bash
py -m pip install django djangorestframework matplotlib seaborn pandas numpy faker
```

### 2. 数据库迁移
```bash
py manage.py migrate
```

### 3. 创建管理员用户
管理员账户已预配置：
- 用户名: `admin`
- 密码: `admin123`

### 4. 生成示例数据
```bash
py manage.py generate_sample_data
```

### 5. 启动开发服务器
```bash
py manage.py runserver
```

## 🌐 访问地址

- **数据分析仪表板**: http://localhost:8000/
- **Django管理后台**: http://localhost:8000/admin/
- **API根地址**: http://localhost:8000/api/

## 📊 API端点

### REST API
- `GET /api/categories/` - 分类列表
- `GET /api/products/` - 产品列表
- `GET /api/customers/` - 客户列表
- `GET /api/orders/` - 订单列表

### 分析API
- `GET /api/analytics/sales/` - 销售分析
- `GET /api/analytics/customers/` - 客户分析
- `GET /api/analytics/products/` - 产品分析
- `GET /api/analytics/categories/` - 分类分析
- `GET /api/analytics/geographic/` - 地理分析

### 图表API
- `GET /api/charts/revenue/` - 收入趋势图
- `GET /api/charts/category-pie/` - 分类占比饼图

### 数据导出
- `GET /api/export/?type=sales&format=csv` - 导出销售数据
- `GET /api/export/?type=customers&format=csv` - 导出客户数据
- `GET /api/export/?type=products&format=csv` - 导出产品数据

## 📈 数据分析功能

### 销售分析
- 收入趋势分析
- 订单量统计
- 平均订单价值
- 增长率计算

### 客户分析
- 客户获取统计
- 客户留存分析
- 客户生命周期价值
- 地理分布分析

### 产品分析
- 热销产品排行
- 利润率分析
- 库存状态监控
- 分类表现对比

## 🎨 技术栈

- **后端**: Django 5.2+, Django REST Framework
- **数据库**: SQLite（演示用）
- **数据分析**: Pandas, NumPy
- **可视化**: Matplotlib, Seaborn, Chart.js
- **前端**: Bootstrap 5, JavaScript (ES6+)
- **图标**: Font Awesome

## 📝 项目结构

```
analytics_demo/
├── analytics/              # 主应用
│   ├── models.py           # 数据模型
│   ├── views.py            # 视图和API
│   ├── serializers.py      # REST序列化器
│   ├── admin.py            # 管理界面配置
│   ├── urls.py             # URL路由
│   ├── management/         # 自定义管理命令
│   └── templates/          # 模板文件
├── analytics_demo/         # 项目配置
│   ├── settings.py         # Django设置
│   └── urls.py             # 主URL配置
├── static/                 # 静态文件
├── db.sqlite3             # SQLite数据库
├── manage.py              # Django管理脚本
├── test_api.py            # 测试脚本
└── README.md              # 项目说明
```

## 🎯 学习价值

这个项目是学习Django的完整参考案例，涵盖：

- **MVC架构模式**的实际应用
- **ORM查询**的深度使用
- **REST API**的标准实现
- **数据可视化**的前后端集成
- **管理界面**的深度定制
- **数据分析**的实际业务场景

## 🚀 扩展建议

1. **用户认证系统** - 添加用户登录和权限控制
2. **实时功能** - 使用Django Channels添加WebSocket
3. **缓存优化** - 集成Redis进行性能优化
4. **任务队列** - 使用Celery处理后台任务
5. **部署配置** - 添加Docker和生产环境配置

## 📄 许可证

本项目仅用于学习和演示目的。