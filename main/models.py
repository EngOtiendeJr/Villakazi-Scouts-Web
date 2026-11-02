from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

# Create your models here.

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    date = models.DateField(
        verbose_name="Start date",
        help_text="Enter the event's start date.",
    )
    end_date = models.DateField(blank=True, null=True, help_text="Optional end date for multi-day events")
    location = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_featured = models.BooleanField(default=False, help_text="Featured events appear on home page")
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return self.title

    def clean(self):
        if self.date and self.end_date and self.end_date < self.date:
            raise ValidationError({'end_date': 'The event end date must be the same as or after its start date.'})


class NewsItem(models.Model):
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=80, blank=True)
    summary = models.TextField(blank=True)
    content = models.TextField()
    image = models.ImageField(upload_to='news/', blank=True, null=True)
    author = models.CharField(max_length=120, blank=True)
    published_at = models.DateTimeField(default=timezone.now)
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-published_at', '-created_at']
        verbose_name = 'news article'
        verbose_name_plural = 'news articles'

    def __str__(self):
        return self.title

class GalleryImage(models.Model):
    class Category(models.TextChoices):
        ADVENTURES = 'adventures', 'Adventures'
        SERVICE = 'service', 'Service'
        TRAINING = 'training', 'Training'
        CAMPS = 'camps', 'Camps'
        EVENTS = 'events', 'Events'
        CAMPS_EVENTS = 'camps-events', 'Camps & Events'
        OTHER = 'other', 'Other'

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ImageField(upload_to='gallery/')
    caption = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=20, choices=Category.choices, default='other')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.event.title} - {self.caption or 'Image'}"

class Patrol(models.Model):
    # These are the current patrols used by the member roster. Historic
    # patrol records can use any name.
    PATROL_CHOICES = [
        ('LIO', 'LIO'),
        ('CAT', 'CAT'),
    ]

    name = models.CharField(max_length=100, unique=True)
    logo = models.ImageField(upload_to='patrols/logos/', blank=True, null=True)
    start_year = models.PositiveSmallIntegerField(blank=True, null=True)
    end_year = models.PositiveSmallIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, verbose_name='Brief details')
    achievements = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['start_year', 'name']
    
    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.start_year and self.end_year and self.end_year < self.start_year:
            raise ValidationError({'end_year': 'The end year cannot be before the start year.'})


class PatrolPhoto(models.Model):
    patrol = models.ForeignKey(Patrol, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='patrols/history/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['uploaded_at', 'id']

    def __str__(self):
        return f"{self.patrol.name} - {self.caption or 'Patrol photo'}"

class PatrolMember(models.Model):
    ROLE_CHOICES = [
        ('PL', 'Patrol Leader'),
        ('APL', 'Assistant Patrol Leader'),
        ('Secretary', 'Secretary'),
        ('Treasurer', 'Treasurer'),
        ('Member', 'Member'),
        ('Other', 'Other'),
    ]

    patrol = models.ForeignKey(Patrol, on_delete=models.CASCADE, related_name='members')
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Member', help_text="Role within the patrol")
    bio = models.TextField(blank=True)
    image = models.ImageField(upload_to='patrol_members/', blank=True, null=True)
    is_active = models.BooleanField(default=True, help_text="Inactive members are kept on record but hidden from the current patrol roster.")
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.patrol.name} ({self.role})"

class CrewLeader(models.Model):
    name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    bio = models.TextField(blank=True)
    image = models.ImageField(upload_to='crew_leaders/', blank=True, null=True)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True, null=True)
    facebook_url = models.URLField(blank=True, null=True)
    instagram_url = models.URLField(blank=True, null=True)
    tiktok_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True, help_text="Inactive leaders are kept on record but hidden from public current-leader sections.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.position}"


class LeadershipRecord(models.Model):
    image = models.ImageField(upload_to='leadership_history/')
    name = models.CharField(max_length=200)
    leadership_position = models.CharField(max_length=200)
    leadership_year = models.CharField(max_length=50, help_text="Enter a year or range, for example 2015–2018.")
    years_of_service = models.CharField(max_length=100)
    achievements = models.TextField()
    bio = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Leadership history record'
        verbose_name_plural = 'Leadership history records'

    def __str__(self):
        return f"{self.name} — {self.leadership_position} ({self.leadership_year})"
