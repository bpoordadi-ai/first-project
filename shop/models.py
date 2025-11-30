from django.db import models
from django.utils.html import format_html

class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="نام محصول")
    price = models.DecimalField(max_digits=20, decimal_places=2, default=0.00, verbose_name="قیمت اصلی")
    discount_percent = models.DecimalField(max_digits=6, decimal_places=2, default=0.00, verbose_name="درصد تخفیف")
    stock = models.PositiveIntegerField(default=0, verbose_name="موجودی")
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="تصویر محصول")

    def final_price(self):
        price = self.price if self.price is not None else 0
        discount = self.discount_percent if self.discount_percent is not None else 0
        final = price * (1 - discount / 100)
        return max(final, 0)

    def formatted_price(self):
        return "{:,}".format(int(self.price)).replace(",", "/")

    def formatted_final_price(self):
        return "{:,}".format(int(self.final_price())).replace(",", "/")

    def image_tag(self):
        if self.image:
            return format_html('<img src="{}" width="100" />', self.image.url)
        return "بدون تصویر"
    image_tag.short_description = 'تصویر'

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"


class Order(models.Model):
    customer_name = models.CharField(max_length=200, verbose_name="نام مشتری")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ سفارش")

    def total_price(self):
        return sum(item.total_price() for item in self.items.all())

    def formatted_total_price(self):
        return "{:,}".format(int(self.total_price())).replace(",", "/")

    def __str__(self):
        return f"سفارش {self.id} - {self.customer_name}"

    class Meta:
        verbose_name = "سفارش"
        verbose_name_plural = "سفارشات"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.product.final_price() * self.quantity

    def formatted_total_price(self):
        return "{:,}".format(int(self.total_price())).replace(",", "/")

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"