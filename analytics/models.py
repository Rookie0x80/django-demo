from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal


class Category(models.Model):
    """产品分类模型"""
    name = models.CharField(max_length=100, verbose_name="分类名称")
    description = models.TextField(blank=True, verbose_name="描述")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    
    class Meta:
        verbose_name = "分类"
        verbose_name_plural = "分类"
        
    def __str__(self):
        return self.name


class Product(models.Model):
    """产品模型"""
    name = models.CharField(max_length=200, verbose_name="产品名称")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="分类")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="价格")
    cost = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="成本")
    stock = models.IntegerField(default=0, verbose_name="库存")
    description = models.TextField(blank=True, verbose_name="描述")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    is_active = models.BooleanField(default=True, verbose_name="是否活跃")
    
    class Meta:
        verbose_name = "产品"
        verbose_name_plural = "产品"
        ordering = ['-created_at']
        
    def __str__(self):
        return self.name
    
    @property
    def profit_margin(self):
        """计算利润率"""
        if isinstance(self.price, Decimal) and self.price > 0:
            return ((self.price - self.cost) / self.price * 100).quantize(Decimal('0.01'))
        return Decimal('0.00')


class Customer(models.Model):
    """客户模型"""
    GENDER_CHOICES = [
        ('M', '男性'),
        ('F', '女性'),
        ('O', '其他'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    email = models.EmailField(unique=True, verbose_name="邮箱")
    first_name = models.CharField(max_length=50, verbose_name="姓")
    last_name = models.CharField(max_length=50, verbose_name="名")
    phone = models.CharField(max_length=20, blank=True, verbose_name="电话")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, verbose_name="性别")
    birth_date = models.DateField(null=True, blank=True, verbose_name="出生日期")
    city = models.CharField(max_length=100, blank=True, verbose_name="城市")
    country = models.CharField(max_length=100, default='中国', verbose_name="国家")
    registration_date = models.DateTimeField(auto_now_add=True, verbose_name="注册时间")
    last_login = models.DateTimeField(null=True, blank=True, verbose_name="最后登录")
    is_active = models.BooleanField(default=True, verbose_name="是否活跃")
    
    class Meta:
        verbose_name = "客户"
        verbose_name_plural = "客户"
        ordering = ['-registration_date']
        
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def age(self):
        """计算年龄"""
        if self.birth_date:
            today = timezone.now().date()
            return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        return None


class Order(models.Model):
    """订单模型"""
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('confirmed', '已确认'),
        ('processing', '处理中'),
        ('shipped', '已发货'),
        ('delivered', '已送达'),
        ('cancelled', '已取消'),
        ('refunded', '已退款'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('credit_card', '信用卡'),
        ('debit_card', '借记卡'),
        ('paypal', 'PayPal'),
        ('alipay', '支付宝'),
        ('wechat', '微信支付'),
        ('cash', '现金'),
    ]
    
    order_number = models.CharField(max_length=20, unique=True, verbose_name="订单号")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name="客户")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="状态")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="支付方式")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="小计")
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="税费")
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="运费")
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="总计")
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="折扣")
    notes = models.TextField(blank=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    shipped_at = models.DateTimeField(null=True, blank=True, verbose_name="发货时间")
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name="送达时间")
    
    class Meta:
        verbose_name = "订单"
        verbose_name_plural = "订单"
        ordering = ['-created_at']
        
    def __str__(self):
        return f"订单 {self.order_number}"
    
    def save(self, *args, **kwargs):
        # 自动生成订单号
        if not self.order_number:
            import uuid
            self.order_number = f"ORD{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """订单项模型"""
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name="订单")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="产品")
    quantity = models.PositiveIntegerField(verbose_name="数量")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="单价")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="总价")
    
    class Meta:
        verbose_name = "订单项"
        verbose_name_plural = "订单项"
        unique_together = ['order', 'product']
        
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        # 自动计算总价
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class UserActivity(models.Model):
    """用户行为记录模型"""
    ACTION_CHOICES = [
        ('login', '登录'),
        ('logout', '登出'),
        ('view_product', '查看产品'),
        ('add_to_cart', '加入购物车'),
        ('remove_from_cart', '移出购物车'),
        ('place_order', '下单'),
        ('search', '搜索'),
        ('register', '注册'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True, blank=True, verbose_name="客户")
    session_id = models.CharField(max_length=40, verbose_name="会话ID")
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name="行为")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True, blank=True, verbose_name="产品")
    page_url = models.URLField(blank=True, verbose_name="页面URL")
    ip_address = models.GenericIPAddressField(verbose_name="IP地址")
    user_agent = models.TextField(blank=True, verbose_name="用户代理")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="时间戳")
    additional_data = models.JSONField(default=dict, blank=True, verbose_name="额外数据")
    
    class Meta:
        verbose_name = "用户行为"
        verbose_name_plural = "用户行为"
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['customer', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]
        
    def __str__(self):
        customer_name = self.customer.full_name if self.customer else "匿名用户"
        return f"{customer_name} - {self.get_action_display()} ({self.timestamp})"


class SalesMetrics(models.Model):
    """销售指标模型 - 用于存储预计算的指标"""
    date = models.DateField(verbose_name="日期")
    total_orders = models.IntegerField(default=0, verbose_name="总订单数")
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="总收入")
    total_profit = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="总利润")
    average_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="平均订单价值")
    new_customers = models.IntegerField(default=0, verbose_name="新客户数")
    returning_customers = models.IntegerField(default=0, verbose_name="回头客数")
    conversion_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="转化率")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    
    class Meta:
        verbose_name = "销售指标"
        verbose_name_plural = "销售指标"
        unique_together = ['date']
        ordering = ['-date']
        
    def __str__(self):
        return f"{self.date} - 收入: ¥{self.total_revenue}"