from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count, Avg
from .models import (
    Category, Product, Customer, Order, OrderItem, 
    UserActivity, SalesMetrics
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'product_count', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    
    def product_count(self, obj):
        return obj.product_set.count()
    product_count.short_description = '产品数量'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['total_price']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'category', 'price', 'cost', 'profit_margin_display', 
        'stock', 'is_active', 'created_at'
    ]
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'profit_margin']
    list_editable = ['price', 'stock', 'is_active']
    
    def profit_margin_display(self, obj):
        margin = obj.profit_margin
        color = 'green' if margin > 20 else 'orange' if margin > 10 else 'red'
        return format_html(
            '<span style="color: {};">{:.2f}%</span>'.format(color, margin)
        )
    profit_margin_display.short_description = '利润率'


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = [
        'full_name', 'email', 'city', 'gender', 'age_display', 
        'order_count', 'total_spent', 'registration_date', 'is_active'
    ]
    list_filter = ['gender', 'city', 'country', 'is_active', 'registration_date']
    search_fields = ['first_name', 'last_name', 'email', 'phone']
    readonly_fields = ['registration_date', 'age']
    date_hierarchy = 'registration_date'
    
    def age_display(self, obj):
        age = obj.age
        return age if age else '-'
    age_display.short_description = '年龄'
    
    def order_count(self, obj):
        return obj.order_set.count()
    order_count.short_description = '订单数'
    
    def total_spent(self, obj):
        total = obj.order_set.aggregate(
            total=Sum('total')
        )['total'] or 0
        return f"¥{total:.2f}"
    total_spent.short_description = '总消费'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_number', 'customer', 'status', 'payment_method', 
        'total', 'item_count', 'created_at'
    ]
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['order_number', 'customer__email', 'customer__first_name', 'customer__last_name']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'
    
    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = '商品数量'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('customer')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'quantity', 'unit_price', 'total_price']
    list_filter = ['order__status', 'product__category']
    search_fields = ['order__order_number', 'product__name']
    readonly_fields = ['total_price']


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = [
        'customer_display', 'action', 'product', 'ip_address', 'timestamp'
    ]
    list_filter = ['action', 'timestamp']
    search_fields = ['customer__email', 'ip_address', 'session_id']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    def customer_display(self, obj):
        if obj.customer:
            return obj.customer.full_name
        return f"匿名 ({obj.session_id[:8]})"
    customer_display.short_description = '客户'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('customer', 'product')


@admin.register(SalesMetrics)
class SalesMetricsAdmin(admin.ModelAdmin):
    list_display = [
        'date', 'total_orders', 'total_revenue_display', 'total_profit_display',
        'average_order_value', 'new_customers', 'conversion_rate_display'
    ]
    list_filter = ['date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'
    
    def total_revenue_display(self, obj):
        return f"¥{obj.total_revenue:,.2f}"
    total_revenue_display.short_description = '总收入'
    
    def total_profit_display(self, obj):
        return f"¥{obj.total_profit:,.2f}"
    total_profit_display.short_description = '总利润'
    
    def conversion_rate_display(self, obj):
        return f"{obj.conversion_rate:.2f}%"
    conversion_rate_display.short_description = '转化率'


# 自定义管理页面标题
admin.site.site_header = "数据分析演示系统"
admin.site.site_title = "Analytics Demo"
admin.site.index_title = "欢迎使用数据分析演示系统"