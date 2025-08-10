import random
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from faker import Faker
from analytics.models import (
    Category, Product, Customer, Order, OrderItem, 
    UserActivity, SalesMetrics
)


class Command(BaseCommand):
    help = '生成示例数据用于演示数据分析功能'
    
    def __init__(self):
        super().__init__()
        self.fake = Faker(['zh_CN'])  # 使用中文数据
        
    def add_arguments(self, parser):
        parser.add_argument(
            '--categories',
            type=int,
            default=10,
            help='要创建的分类数量'
        )
        parser.add_argument(
            '--products',
            type=int,
            default=100,
            help='要创建的产品数量'
        )
        parser.add_argument(
            '--customers',
            type=int,
            default=500,
            help='要创建的客户数量'
        )
        parser.add_argument(
            '--orders',
            type=int,
            default=1000,
            help='要创建的订单数量'
        )
        parser.add_argument(
            '--activities',
            type=int,
            default=5000,
            help='要创建的用户行为记录数量'
        )
        parser.add_argument(
            '--days',
            type=int,
            default=90,
            help='生成多少天的历史数据'
        )

    def handle(self, *args, **options):
        self.stdout.write('开始生成示例数据...')
        
        # 清理现有数据（可选）
        if input('是否清理现有数据？(y/N): ').lower() == 'y':
            self.clear_existing_data()
        
        # 生成数据
        categories = self.create_categories(options['categories'])
        products = self.create_products(options['products'], categories)
        customers = self.create_customers(options['customers'])
        orders = self.create_orders(options['orders'], customers, products)
        self.create_user_activities(options['activities'], customers, products)
        self.create_sales_metrics(options['days'])
        
        self.stdout.write(
            self.style.SUCCESS(
                f'成功生成示例数据：'
                f'{len(categories)}个分类，'
                f'{len(products)}个产品，'
                f'{len(customers)}个客户，'
                f'{len(orders)}个订单'
            )
        )

    def clear_existing_data(self):
        """清理现有数据"""
        self.stdout.write('清理现有数据...')
        UserActivity.objects.all().delete()
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Customer.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()
        SalesMetrics.objects.all().delete()

    def create_categories(self, count):
        """创建产品分类"""
        self.stdout.write(f'创建 {count} 个分类...')
        
        category_names = [
            '电子产品', '服装配饰', '家居用品', '美妆护肤', '运动户外',
            '食品饮料', '图书音像', '汽车用品', '母婴用品', '宠物用品',
            '办公用品', '工具建材', '园艺用品', '珠宝首饰', '健康保健'
        ]
        
        categories = []
        for i in range(min(count, len(category_names))):
            category = Category.objects.create(
                name=category_names[i],
                description=self.fake.text(max_nb_chars=200)
            )
            categories.append(category)
            
        return categories

    def create_products(self, count, categories):
        """创建产品"""
        self.stdout.write(f'创建 {count} 个产品...')
        
        products = []
        for i in range(count):
            cost = Decimal(str(random.uniform(10, 500)))
            price = cost * Decimal(str(random.uniform(1.2, 3.0)))  # 20%-200%的利润率
            
            product = Product.objects.create(
                name=self.fake.word() + ' ' + self.fake.word(),
                category=random.choice(categories),
                price=price.quantize(Decimal('0.01')),
                cost=cost.quantize(Decimal('0.01')),
                stock=random.randint(0, 1000),
                description=self.fake.text(max_nb_chars=300),
                is_active=random.choice([True] * 9 + [False])  # 90%活跃
            )
            products.append(product)
            
        return products

    def create_customers(self, count):
        """创建客户"""
        self.stdout.write(f'创建 {count} 个客户...')
        
        cities = ['北京', '上海', '深圳', '广州', '杭州', '成都', '武汉', '西安', '南京', '天津']
        
        customers = []
        for i in range(count):
            # 注册时间在过去90天内
            registration_date = timezone.now() - timedelta(days=random.randint(0, 90))
            
            customer = Customer.objects.create(
                email=self.fake.unique.email(),
                first_name=self.fake.first_name(),
                last_name=self.fake.last_name(),
                phone=self.fake.phone_number(),
                gender=random.choice(['M', 'F', 'O']),
                birth_date=self.fake.date_of_birth(minimum_age=18, maximum_age=80),
                city=random.choice(cities),
                country='中国',
                registration_date=registration_date,
                last_login=registration_date + timedelta(days=random.randint(0, 30)),
                is_active=random.choice([True] * 8 + [False] * 2)  # 80%活跃
            )
            customers.append(customer)
            
        return customers

    def create_orders(self, count, customers, products):
        """创建订单"""
        self.stdout.write(f'创建 {count} 个订单...')
        
        payment_methods = ['credit_card', 'alipay', 'wechat', 'paypal']
        statuses = ['delivered', 'shipped', 'processing', 'confirmed', 'cancelled']
        status_weights = [60, 20, 10, 5, 5]  # 大部分订单已完成
        
        orders = []
        # 计算基准日期（今天）
        base_date = timezone.now().date()
        
        for i in range(count):
            customer = random.choice(customers)
            
            # 订单创建时间 - 分布在过去30天内
            days_ago = random.randint(0, 30)
            hours = random.randint(0, 23)
            minutes = random.randint(0, 59)
            seconds = random.randint(0, 59)
            
            # 直接构造时间
            created_at = timezone.now() - timedelta(
                days=days_ago,
                hours=hours,
                minutes=minutes,
                seconds=seconds
            )
            
            # 选择订单状态
            status = random.choices(statuses, weights=status_weights)[0]
            
            order = Order.objects.create(
                customer=customer,
                status=status,
                payment_method=random.choice(payment_methods),
                subtotal=Decimal('0'),
                tax=Decimal('0'),
                shipping_cost=Decimal(str(random.uniform(0, 50))),
                total=Decimal('0'),
                discount=Decimal(str(random.uniform(0, 100))),
                created_at=created_at
            )
            
            # 为订单添加商品项
            num_items = random.randint(1, 5)
            selected_products = random.sample(products, min(num_items, len(products)))
            
            subtotal = Decimal('0')
            for product in selected_products:
                quantity = random.randint(1, 3)
                unit_price = product.price * Decimal(str(random.uniform(0.8, 1.0)))  # 可能有折扣
                
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    unit_price=unit_price
                )
                
                subtotal += quantity * unit_price
            
            # 更新订单总计
            order.subtotal = subtotal
            order.tax = subtotal * Decimal('0.13')  # 13%税率
            order.total = order.subtotal + order.tax + order.shipping_cost - order.discount
            order.save()
            
            orders.append(order)
            
        return orders

    def create_user_activities(self, count, customers, products):
        """创建用户行为记录"""
        self.stdout.write(f'创建 {count} 条用户行为记录...')
        
        actions = ['login', 'view_product', 'add_to_cart', 'search', 'logout']
        action_weights = [10, 40, 20, 20, 10]
        
        for i in range(count):
            customer = random.choice(customers) if random.random() > 0.2 else None  # 20%匿名用户
            action = random.choices(actions, weights=action_weights)[0]
            
            activity_data = {
                'customer': customer,
                'session_id': uuid.uuid4().hex,
                'action': action,
                'ip_address': self.fake.ipv4(),
                'user_agent': self.fake.user_agent(),
                'timestamp': timezone.now() - timedelta(
                    days=random.randint(0, 90),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59)
                )
            }
            
            if action in ['view_product', 'add_to_cart']:
                activity_data['product'] = random.choice(products)
            
            if action == 'search':
                activity_data['additional_data'] = {
                    'search_term': random.choice(['手机', '笔记本', '耳机', '键盘', '鼠标'])
                }
            
            UserActivity.objects.create(**activity_data)

    def create_sales_metrics(self, days):
        """创建销售指标数据"""
        self.stdout.write(f'计算 {days} 天的销售指标...')
        
        for i in range(days):
            date = (timezone.now() - timedelta(days=i)).date()
            
            # 计算当天的指标
            daily_orders = Order.objects.filter(
                created_at__date=date
            )
            
            total_orders = daily_orders.count()
            total_revenue = daily_orders.aggregate(
                total=Sum('total')
            )['total'] or Decimal('0')
            
            # 计算利润（简化计算）
            total_profit = total_revenue * Decimal('0.3')  # 假设30%利润率
            
            avg_order_value = total_revenue / total_orders if total_orders > 0 else Decimal('0')
            
            # 新客户数
            new_customers = Customer.objects.filter(
                registration_date__date=date
            ).count()
            
            # 模拟转化率
            conversion_rate = Decimal(str(random.uniform(2, 8)))
            
            SalesMetrics.objects.update_or_create(
                date=date,
                defaults={
                    'total_orders': total_orders,
                    'total_revenue': total_revenue,
                    'total_profit': total_profit,
                    'average_order_value': avg_order_value,
                    'new_customers': new_customers,
                    'returning_customers': total_orders - new_customers,
                    'conversion_rate': conversion_rate
                }
            )
