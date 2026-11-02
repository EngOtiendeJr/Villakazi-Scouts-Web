from django.db import models


class Product(models.Model):
    class Category(models.TextChoices):
        SCOUT_MERCHANDISE = 'scout-merchandise', 'Scout Merchandise'
        OUTDOOR = 'outdoor', 'Outdoor'
        STATIONERY = 'stationery', 'Stationery'
        ACCESSORIES = 'accessories', 'Accessories'
        PRINTING = 'printing', 'Printing'
        CREW_MERCHANDISE = 'crew-merchandise', 'Crew Merchandise'

    name = models.CharField(max_length=160)
    category = models.CharField(max_length=30, choices=Category.choices)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='marketplace/products/')
    is_featured = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', 'name']

    def __str__(self):
        return self.name


class Service(models.Model):
    class Category(models.TextChoices):
        PRINTING = 'printing', 'Printing'
        MEDIA = 'media', 'Media'
        EVENTS = 'events', 'Events'
        BRANDING = 'branding', 'Branding'
        CREATIVE = 'creative', 'Creative Design'
        DIGITAL = 'digital', 'Digital Support'

    name = models.CharField(max_length=160)
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.TextField()
    image = models.ImageField(upload_to='marketplace/services/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name
