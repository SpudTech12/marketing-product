# Django admin registrations with list displays and filters
from django.contrib import admin
from .models import User, Product, Campaign, Ad, AdPerformance, Lead, Review


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'name', 'email', 'role', 'phone')
    list_filter = ('role',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'advertiser', 'price', 'category', 'stock')
    search_fields = ('name',)


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('name', 'advertiser', 'platform', 'status', 'budget', 'start_date', 'end_date')


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ('id', 'campaign', 'product', 'cta_button')


@admin.register(AdPerformance)
class AdPerformanceAdmin(admin.ModelAdmin):
    list_display = ('ad', 'date', 'views', 'clicks', 'leads', 'spend')


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'product', 'advertiser', 'status', 'timestamp')
    list_filter = ('status',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'rating', 'status', 'created_at')
    list_filter = ('status', 'rating', 'user__role')
    search_fields = ('user__username', 'comment')
    list_editable = ('status',)
