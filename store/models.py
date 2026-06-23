from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=15, blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    birthdate = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    points = models.IntegerField(default=0)
    balance = models.IntegerField(default=0)
    cart_data = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return None

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    product_id = models.IntegerField()
    name = models.CharField(max_length=255)
    image = models.URLField(blank=True, null=True)
    price = models.CharField(max_length=50, blank=True, null=True)
    rating = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'product_id']

    def __str__(self):
        return f"{self.user.username} - {self.name}"

class Checkout(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Diproses', 'Diproses'),
        ('Dikirim', 'Dikirim'),
        ('Selesai', 'Selesai'),
        ('Batal', 'Batal'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='checkouts')
    product_name = models.CharField(max_length=255)
    product_image = models.URLField(blank=True, null=True)
    total_price = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.user.username} - {self.status}"

class ProductCategory(models.Model):
    name = models.CharField(max_length=100)
    api_name = models.CharField(max_length=100, blank=True, null=True)
    icon = models.CharField(max_length=50, default='fa-solid fa-tags')
    image = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Product Categories"