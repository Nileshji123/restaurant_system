from django.db import models


class FoodItem(models.Model):
    name = models.CharField(max_length=120)
    price = models.FloatField()
    category = models.CharField(max_length=80, blank=True, default="Snacks")
    food_type = models.CharField(max_length=20, blank=True, default="veg")
    food_quanitity = models.CharField(max_length=50, blank=True, default="Full")
    img = models.ImageField(upload_to="food_images/", blank=True, null=True)

    def __str__(self):
        return self.name


class Order(models.Model):
    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, blank=True)
    items_json = models.TextField()
    total_amount = models.FloatField()
    upi_id = models.CharField(max_length=100, default="sankadiyan@oksbi")
    utr_ref = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=40, default="Paid & Sent to Farmer")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer_name} (Rs. {self.total_amount})"