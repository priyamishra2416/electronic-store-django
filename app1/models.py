from django.contrib.auth.models import User
from django.db import models


class Contact(models.Model):
    FName = models.CharField(max_length=20)
    Email = models.EmailField()
    PhoneNumber = models.IntegerField()
    Comment = models.TextField()

    def __str__(self):
        return self.FName


class Category(models.Model):
    category_name = models.CharField(max_length=50)
    cat_img = models.ImageField(upload_to='category_image')

    def __str__(self):
        return self.category_name


class Items(models.Model):
    cat_name = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    item_name = models.CharField(max_length=20)
    stock = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    img = models.ImageField(upload_to='items_images')
    is_published = models.BooleanField(default=False)
    rating = models.PositiveSmallIntegerField(default=1)

    def __str__(self):
        return self.item_name


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='carts')
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    def __str__(self):
        return f"Cart - {self.user.username}"

    @property
    def total_amount(self):
        return sum(item.subtotal for item in self.items.select_related('product'))


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Items, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.product.item_name} x {self.quantity}"

    @property
    def subtotal(self):
        return self.product.price * self.quantity


class Order(models.Model):
    PAYMENT_STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', null=True, blank=True)
    name = models.CharField(max_length=100, default='')
    email = models.EmailField(default='')
    phone = models.CharField(max_length=15, default='')
    address = models.TextField(default='')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='Pending')
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        username = self.user.username if self.user else "guest"
        return f"Order #{self.id} - {username}"
