import json
from datetime import datetime, timedelta
from decimal import Decimal
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.db.models import (
    Sum, Count, Avg, Q, F, Case, When, 
    IntegerField, DecimalField, DateField
)
from django.db.models.functions import (
    TruncDate, TruncWeek, TruncMonth, Extract
)
from django.utils import timezone
from django.views.generic import TemplateView
from rest_framework import generics, viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import io
import base64

from .models import (
    Category, Product, Customer, Order, OrderItem, 
    UserActivity, SalesMetrics
)
from .serializers import (
    CategorySerializer, ProductSerializer, CustomerSerializer,
    OrderSerializer, SalesMetricsSerializer, SalesAnalyticsSerializer,
    CustomerAnalyticsSerializer, ProductAnalyticsSerializer,
    CategoryAnalyticsSerializer, GeographicAnalyticsSerializer,
    TimeSeriesDataSerializer
)


# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class DashboardView(TemplateView):
    """数据分析仪表板主页面"""
    template_name = 'analytics/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 获取基础统计数据
        context.update({
            'total_customers': Customer.objects.count(),
            'total_products': Product.objects.count(),
            'total_orders': Order.objects.count(),
            'total_revenue': Order.objects.aggregate(
                total=Sum('total')
            )['total'] or 0,
        })
        
        return context


# REST API ViewSets
class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """分类视图集"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = StandardResultsSetPagination


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """产品视图集"""
    queryset = Product.objects.select_related('category')
    serializer_class = ProductSerializer
    pagination_class = StandardResultsSetPagination
    
    @action(detail=False, methods=['get'])
    def top_selling(self, request):
        """获取热销产品"""
        limit = int(request.query_params.get('limit', 10))
        
        products = Product.objects.annotate(
            total_sold=Sum('orderitem__quantity'),
            revenue=Sum('orderitem__total_price')
        ).filter(
            total_sold__isnull=False
        ).order_by('-total_sold')[:limit]
        
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def most_profitable(self, request):
        """获取最盈利产品"""
        limit = int(request.query_params.get('limit', 10))
        
        products = Product.objects.annotate(
            revenue=Sum('orderitem__total_price')
        ).filter(
            revenue__isnull=False
        ).order_by('-profit_margin', '-revenue')[:limit]
        
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)


class CustomerViewSet(viewsets.ReadOnlyModelViewSet):
    """客户视图集"""
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    pagination_class = StandardResultsSetPagination
    
    @action(detail=False, methods=['get'])
    def top_customers(self, request):
        """获取顶级客户"""
        limit = int(request.query_params.get('limit', 10))
        
        customers = Customer.objects.annotate(
            total_spent=Sum('order__total'),
            order_count=Count('order')
        ).filter(
            total_spent__isnull=False
        ).order_by('-total_spent')[:limit]
        
        serializer = self.get_serializer(customers, many=True)
        return Response(serializer.data)


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """订单视图集"""
    queryset = Order.objects.select_related('customer')
    serializer_class = OrderSerializer
    pagination_class = StandardResultsSetPagination


# 数据分析API视图
@api_view(['GET'])
def sales_analytics(request):
    """销售分析API"""
    period = request.query_params.get('period', 'daily')  # daily, weekly, monthly
    days = int(request.query_params.get('days', 30))
    
    # 为演示目的，返回模拟的趋势数据
    import json
    import os
    from pathlib import Path
    
    # 直接使用项目根目录中的模拟数据文件
    from django.conf import settings
    mock_file = settings.BASE_DIR / 'mock_sales_data.json'
    # 如果不存在，尝试当前目录
    if not mock_file.exists():
        mock_file = Path(__file__).parent.parent.parent / 'demo' / 'mock_sales_data.json'
    if not mock_file.exists():
        mock_file = Path('/home/rookie/demo/mock_sales_data.json')
    
    if mock_file.exists():
        try:
            with open(mock_file, 'r') as f:
                mock_data = json.load(f)
            
            # 只返回请求的天数
            result = mock_data[-days:] if days <= len(mock_data) else mock_data
            
            serializer = SalesAnalyticsSerializer(result, many=True)
            return Response(serializer.data)
        except Exception as e:
            pass  # 如果读取失败，使用原始逻辑
    
    # 原始逻辑作为备选
    start_date = timezone.now().date() - timedelta(days=days)
    end_date = timezone.now().date()
    
    # 根据时间段选择截断函数
    if period == 'weekly':
        trunc_func = TruncWeek
        date_format = '%Y-W%U'
    elif period == 'monthly':
        trunc_func = TruncMonth
        date_format = '%Y-%m'
    else:
        trunc_func = TruncDate
        date_format = '%Y-%m-%d'
    
    # 聚合销售数据
    sales_data = Order.objects.filter(
        created_at__date__range=[start_date, end_date]
    ).annotate(
        period_date=trunc_func('created_at')
    ).values(
        'period_date'
    ).annotate(
        total_revenue=Sum('total'),
        total_orders=Count('id'),
        average_order_value=Avg('total')
    ).order_by('period_date')
    
    # 计算增长率
    result = []
    prev_revenue = None
    
    for item in sales_data:
        growth_rate = None
        if prev_revenue and prev_revenue > 0:
            growth_rate = ((item['total_revenue'] - prev_revenue) / prev_revenue * 100)
        
        result.append({
            'period': item['period_date'].strftime(date_format),
            'total_revenue': item['total_revenue'] or 0,
            'total_orders': item['total_orders'],
            'average_order_value': item['average_order_value'] or 0,
            'growth_rate': growth_rate
        })
        
        prev_revenue = item['total_revenue']
    
    serializer = SalesAnalyticsSerializer(result, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def customer_analytics(request):
    """客户分析API"""
    days = int(request.query_params.get('days', 30))
    start_date = timezone.now().date() - timedelta(days=days)
    
    # 客户统计
    total_customers = Customer.objects.count()
    new_customers = Customer.objects.filter(
        registration_date__date__gte=start_date
    ).count()
    
    # 活跃客户（有订单的客户）
    active_customers = Customer.objects.filter(
        order__created_at__date__gte=start_date
    ).distinct().count()
    
    # 客户留存率（简化计算）
    retention_rate = Decimal(str(active_customers / total_customers * 100)) if total_customers > 0 else Decimal('0')
    
    # 平均客户生命周期价值
    avg_clv = Customer.objects.aggregate(
        avg_clv=Avg('order__total')
    )['avg_clv'] or Decimal('0')
    
    data = {
        'total_customers': total_customers,
        'new_customers': new_customers,
        'active_customers': active_customers,
        'customer_retention_rate': retention_rate.quantize(Decimal('0.01')),
        'avg_customer_lifetime_value': avg_clv.quantize(Decimal('0.01')) if isinstance(avg_clv, Decimal) else Decimal(str(avg_clv)).quantize(Decimal('0.01'))
    }
    
    serializer = CustomerAnalyticsSerializer(data)
    return Response(serializer.data)


@api_view(['GET'])
def product_analytics(request):
    """产品分析API"""
    limit = int(request.query_params.get('limit', 100))
    
    products = Product.objects.annotate(
        total_sold=Sum('orderitem__quantity'),
        revenue=Sum('orderitem__total_price')
    ).filter(
        total_sold__isnull=False
    ).order_by('-revenue')[:limit]
    
    result = []
    for product in products:
        result.append({
            'product_id': product.id,
            'product_name': product.name,
            'category': product.category.name,
            'total_sold': product.total_sold or 0,
            'revenue': product.revenue or 0,
            'profit_margin': product.profit_margin
        })
    
    serializer = ProductAnalyticsSerializer(result, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def category_analytics(request):
    """分类分析API"""
    categories = Category.objects.annotate(
        product_count=Count('product'),
        total_revenue=Sum('product__orderitem__total_price')
    ).filter(
        total_revenue__isnull=False
    ).order_by('-total_revenue')
    
    # 计算总收入用于百分比计算
    total_all_revenue = sum(c.total_revenue or 0 for c in categories)
    
    result = []
    for category in categories:
        revenue = category.total_revenue or 0
        percentage = (revenue / total_all_revenue * 100) if total_all_revenue > 0 else 0
        
        result.append({
            'category_id': category.id,
            'category_name': category.name,
            'product_count': category.product_count,
            'total_revenue': revenue,
            'revenue_percentage': percentage
        })
    
    serializer = CategoryAnalyticsSerializer(result, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def geographic_analytics(request):
    """地理分析API"""
    geographic_data = Customer.objects.values(
        'city'
    ).annotate(
        customer_count=Count('id'),
        total_revenue=Sum('order__total'),
        average_order_value=Avg('order__total')
    ).filter(
        total_revenue__isnull=False
    ).order_by('-total_revenue')
    
    serializer = GeographicAnalyticsSerializer(geographic_data, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def revenue_chart(request):
    """生成收入图表"""
    days = int(request.query_params.get('days', 30))
    start_date = timezone.now().date() - timedelta(days=days)
    
    # 获取每日收入数据
    daily_revenue = Order.objects.filter(
        created_at__date__gte=start_date
    ).annotate(
        date=TruncDate('created_at')
    ).values(
        'date'
    ).annotate(
        revenue=Sum('total')
    ).order_by('date')
    
    # 转换为DataFrame
    df = pd.DataFrame(list(daily_revenue))
    if df.empty:
        return JsonResponse({'error': '没有数据'}, status=404)
    
    df['date'] = pd.to_datetime(df['date'])
    df['revenue'] = df['revenue'].astype(float)
    
    # 创建图表
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=df, x='date', y='revenue', marker='o')
    plt.title('每日收入趋势', fontsize=16)
    plt.xlabel('日期', fontsize=12)
    plt.ylabel('收入 (元)', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # 将图表转换为base64字符串
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    plt.close()
    
    graphic = base64.b64encode(image_png).decode('utf-8')
    
    return JsonResponse({
        'chart': graphic,
        'data': list(daily_revenue)
    })


@api_view(['GET'])
def category_pie_chart(request):
    """生成分类饼图"""
    categories = Category.objects.annotate(
        revenue=Sum('product__orderitem__total_price')
    ).filter(
        revenue__isnull=False
    ).order_by('-revenue')[:8]  # 取前8个分类
    
    if not categories:
        return JsonResponse({'error': '没有数据'}, status=404)
    
    # 准备数据
    labels = [cat.name for cat in categories]
    sizes = [float(cat.revenue) for cat in categories]
    
    # 创建饼图
    plt.figure(figsize=(10, 8))
    colors = sns.color_palette('Set3', len(labels))
    
    wedges, texts, autotexts = plt.pie(
        sizes, labels=labels, autopct='%1.1f%%',
        colors=colors, startangle=90
    )
    
    plt.title('各分类收入占比', fontsize=16)
    plt.axis('equal')
    
    # 将图表转换为base64字符串
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    plt.close()
    
    graphic = base64.b64encode(image_png).decode('utf-8')
    
    return JsonResponse({
        'chart': graphic,
        'data': [{'category': cat.name, 'revenue': float(cat.revenue)} for cat in categories]
    })


@api_view(['GET'])
def export_data(request):
    """导出数据API"""
    export_type = request.query_params.get('type', 'sales')
    format_type = request.query_params.get('format', 'json')
    
    if export_type == 'sales':
        data = list(Order.objects.values(
            'order_number', 'customer__email', 'status', 'total', 'created_at'
        ))
    elif export_type == 'customers':
        data = list(Customer.objects.values(
            'email', 'first_name', 'last_name', 'city', 'registration_date'
        ))
    elif export_type == 'products':
        data = list(Product.objects.values(
            'name', 'category__name', 'price', 'stock', 'created_at'
        ))
    else:
        return Response({'error': '不支持的导出类型'}, status=400)
    
    if format_type == 'csv':
        import csv
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{export_type}.csv"'
        
        if data:
            writer = csv.DictWriter(response, fieldnames=data[0].keys())
            writer.writeheader()
            for row in data:
                writer.writerow(row)
        
        return response
    
    return JsonResponse(data, safe=False)