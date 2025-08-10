from rest_framework import serializers
from django.db.models import Sum, Count, Avg, F
from .models import (
    Category, Product, Customer, Order, OrderItem, 
    UserActivity, SalesMetrics
)


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.SerializerMethodField()
    total_revenue = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'product_count', 'total_revenue', 'created_at']
    
    def get_product_count(self, obj):
        return obj.product_set.count()
    
    def get_total_revenue(self, obj):
        return obj.product_set.aggregate(
            total=Sum('orderitem__total_price')
        )['total'] or 0


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    profit_margin = serializers.ReadOnlyField()
    total_sold = serializers.SerializerMethodField()
    revenue = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'category', 'category_name', 'price', 'cost', 
            'profit_margin', 'stock', 'total_sold', 'revenue', 'created_at'
        ]
    
    def get_total_sold(self, obj):
        return obj.orderitem_set.aggregate(
            total=Sum('quantity')
        )['total'] or 0
    
    def get_revenue(self, obj):
        return obj.orderitem_set.aggregate(
            total=Sum('total_price')
        )['total'] or 0


class CustomerSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    order_count = serializers.SerializerMethodField()
    total_spent = serializers.SerializerMethodField()
    avg_order_value = serializers.SerializerMethodField()
    
    class Meta:
        model = Customer
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name', 
            'gender', 'age', 'city', 'order_count', 'total_spent', 
            'avg_order_value', 'registration_date'
        ]
    
    def get_order_count(self, obj):
        return obj.order_set.count()
    
    def get_total_spent(self, obj):
        return obj.order_set.aggregate(
            total=Sum('total')
        )['total'] or 0
    
    def get_avg_order_value(self, obj):
        avg = obj.order_set.aggregate(
            avg=Avg('total')
        )['avg']
        return float(avg) if avg else 0


class OrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_email = serializers.CharField(source='customer.email', read_only=True)
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer', 'customer_name', 'customer_email',
            'status', 'payment_method', 'subtotal', 'tax', 'shipping_cost',
            'total', 'discount', 'item_count', 'created_at'
        ]
    
    def get_item_count(self, obj):
        return obj.items.count()


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = [
            'id', 'order', 'order_number', 'product', 'product_name',
            'quantity', 'unit_price', 'total_price'
        ]


class UserActivitySerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = UserActivity
        fields = [
            'id', 'customer', 'customer_name', 'session_id', 'action',
            'product', 'product_name', 'page_url', 'ip_address', 'timestamp'
        ]


class SalesMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalesMetrics
        fields = [
            'date', 'total_orders', 'total_revenue', 'total_profit',
            'average_order_value', 'new_customers', 'returning_customers',
            'conversion_rate'
        ]


# 分析数据的专用序列化器
class SalesAnalyticsSerializer(serializers.Serializer):
    """销售分析数据序列化器"""
    period = serializers.CharField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_orders = serializers.IntegerField()
    average_order_value = serializers.DecimalField(max_digits=10, decimal_places=2)
    growth_rate = serializers.DecimalField(max_digits=5, decimal_places=2, allow_null=True)


class CustomerAnalyticsSerializer(serializers.Serializer):
    """客户分析数据序列化器"""
    total_customers = serializers.IntegerField()
    new_customers = serializers.IntegerField()
    active_customers = serializers.IntegerField()
    customer_retention_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    avg_customer_lifetime_value = serializers.DecimalField(max_digits=10, decimal_places=2)


class ProductAnalyticsSerializer(serializers.Serializer):
    """产品分析数据序列化器"""
    product_id = serializers.IntegerField()
    product_name = serializers.CharField()
    category = serializers.CharField()
    total_sold = serializers.IntegerField()
    revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    profit_margin = serializers.DecimalField(max_digits=5, decimal_places=2)


class CategoryAnalyticsSerializer(serializers.Serializer):
    """分类分析数据序列化器"""
    category_id = serializers.IntegerField()
    category_name = serializers.CharField()
    product_count = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    revenue_percentage = serializers.DecimalField(max_digits=5, decimal_places=2)


class GeographicAnalyticsSerializer(serializers.Serializer):
    """地理分析数据序列化器"""
    city = serializers.CharField()
    customer_count = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    average_order_value = serializers.DecimalField(max_digits=10, decimal_places=2)


class TimeSeriesDataSerializer(serializers.Serializer):
    """时间序列数据序列化器"""
    date = serializers.DateField()
    value = serializers.DecimalField(max_digits=12, decimal_places=2)
    label = serializers.CharField()
