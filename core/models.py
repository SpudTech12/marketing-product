# Database models for users, products, campaigns, ads, performance, and leads
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator


# Custom user model with role-based access control
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('advertiser', 'Advertiser/Seller'),
        ('customer', 'Customer'),
        ('ad_approver', 'Ad Approver'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=20, blank=True)
    name = models.CharField(max_length=150, blank=True)

    def __str__(self):
        """Handle __str__ operation."""
        return self.username


class Product(models.Model):
    CATEGORY_CHOICES = (
        ('electronics', 'Electronics'),
        ('fashion', 'Fashion'),
        ('home', 'Home & Garden'),
        ('beauty', 'Beauty'),
        ('sports', 'Sports'),
        ('other', 'Other'),
    )
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('pending_review', 'Pending Review'),
        ('active', 'Active'),
        ('rejected', 'Rejected'),
    )
    advertiser = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_review')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_products')
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Handle __str__ operation."""
        return self.name


class Campaign(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
    )
    PLATFORM_CHOICES = (
        ('facebook', 'Facebook'),
        ('tiktok', 'TikTok'),
        ('instagram', 'Instagram'),
        ('whatsapp', 'WhatsApp'),
        ('google', 'Google'),
    )
    advertiser = models.ForeignKey(User, on_delete=models.CASCADE, related_name='campaigns')
    name = models.CharField(max_length=200)
    budget = models.DecimalField(max_digits=12, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    target_audience = models.TextField(blank=True)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default='facebook')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Handle __str__ operation."""
        return self.name


class Ad(models.Model):
    CTA_CHOICES = (
        ('learn_more', 'Learn More'),
        ('shop_now', 'Shop Now'),
        ('sign_up', 'Sign Up'),
        ('contact_us', 'Contact Us'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='ads')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name='ads')
    media = models.FileField(upload_to='ads/', blank=True, null=True)
    ad_copy = models.TextField()
    destination_link = models.URLField(blank=True)
    cta_button = models.CharField(max_length=20, choices=CTA_CHOICES, default='learn_more')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_ads')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Handle __str__ operation."""
        return f"Ad #{self.id} - {self.campaign.name}"

    def get_media_url(self):
        """Return the publicly accessible media URL, or None if no media."""
        if self.media:
            try:
                return self.media.url
            except Exception:
                return None
        return None


class AdPerformance(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='performances')
    date = models.DateField()
    views = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    leads = models.PositiveIntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ('ad', 'date')

    def __str__(self):
        """Handle __str__ operation."""
        return f"{self.ad} - {self.date}"


class Lead(models.Model):
    STATUS_CHOICES = (
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('converted', 'Converted'),
        ('not_interested', 'Not Interested'),
    )
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads')
    advertiser = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_leads')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads')
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Handle __str__ operation."""
        return f"{self.name} - {self.product}"


class Review(models.Model):
    """User reviews and feedback for the marketing system."""
    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Rating from 1 to 5 stars.'
    )
    comment = models.TextField(help_text='Share your opinion, experience, complaint or suggestion.')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('user',)

    def __str__(self):
        return f"Review by {self.user.username} - {self.get_status_display()}"
