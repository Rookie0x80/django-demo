from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# 创建路由器并注册ViewSets
router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet)
router.register(r'products', views.ProductViewSet)
router.register(r'customers', views.CustomerViewSet)
router.register(r'orders', views.OrderViewSet)

app_name = 'analytics'

urlpatterns = [
    # 仪表板页面
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # REST API路由
    path('api/', include(router.urls)),
    
    # 分析API端点
    path('api/analytics/sales/', views.sales_analytics, name='sales_analytics'),
    path('api/analytics/customers/', views.customer_analytics, name='customer_analytics'),
    path('api/analytics/products/', views.product_analytics, name='product_analytics'),
    path('api/analytics/categories/', views.category_analytics, name='category_analytics'),
    path('api/analytics/geographic/', views.geographic_analytics, name='geographic_analytics'),
    
    # 图表API端点
    path('api/charts/revenue/', views.revenue_chart, name='revenue_chart'),
    path('api/charts/category-pie/', views.category_pie_chart, name='category_pie_chart'),
    
    # 数据导出
    path('api/export/', views.export_data, name='export_data'),
]
