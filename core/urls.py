# URL routing for core application
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('how-it-works/', views.how_it_works, name='how_it_works'),
    path('our-story/', views.our_story, name='our_story'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),

    path('products/', views.product_list, name='product_list'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:pk>/edit/', views.product_update, name='product_update'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('products/<int:product_pk>/interest/', views.express_interest, name='express_interest'),

    path('campaigns/', views.campaign_list, name='campaign_list'),
    path('campaigns/create/', views.campaign_create, name='campaign_create'),
    path('campaigns/<int:pk>/', views.campaign_detail, name='campaign_detail'),
    path('campaigns/<int:pk>/edit/', views.campaign_update, name='campaign_update'),
    path('campaigns/<int:pk>/delete/', views.campaign_delete, name='campaign_delete'),
    path('campaigns/<int:campaign_pk>/ads/create/', views.ad_create, name='ad_create'),
    path('ads/<int:pk>/preview/', views.ad_preview, name='ad_preview'),
    path('ads/<int:pk>/click/', views.track_click, name='track_click'),
    path('ads/<int:ad_pk>/view/', views.track_view, name='track_view'),
    path('ads/<int:pk>/delete/', views.ad_delete, name='ad_delete'),
    path('ads/<int:pk>/edit/', views.ad_update, name='ad_update'),

    path('leads/', views.lead_list, name='lead_list'),
    path('leads/<int:pk>/status/', views.lead_update_status, name='lead_update_status'),

    path('users/', views.admin_users, name='admin_users'),
    path('users/create/', views.admin_create_user, name='admin_create_user'),
    path('users/<int:pk>/edit-role/', views.admin_edit_role, name='admin_edit_role'),
    path('users/<int:pk>/toggle-active/', views.admin_toggle_active, name='admin_toggle_active'),
    path('users/<int:pk>/delete/', views.admin_delete_user, name='admin_delete_user'),
path('ads/pending/', views.pending_ads, name='pending_ads'),
    path('ads/<int:pk>/approve/', views.approve_ad, name='approve_ad'),
    path('ads/<int:pk>/reject/', views.reject_ad, name='reject_ad'),
path('products/pending/', views.pending_products, name='pending_products'),
    path('products/<int:pk>/approve/', views.approve_product, name='approve_product'),
    path('products/<int:pk>/reject/', views.reject_product, name='reject_product'),

    # Reviews & Feedback
    path('reviews/', views.review_list, name='review_list'),
    path('reviews/submit/', views.review_submit, name='review_submit'),
    path('reviews/<int:pk>/edit/', views.review_edit, name='review_edit'),
    path('reviews/<int:pk>/delete/', views.review_delete, name='review_delete'),
    path('reviews/admin/', views.admin_reviews, name='admin_reviews'),
    path('reviews/<int:pk>/approve/', views.admin_approve_review, name='admin_approve_review'),
    path('reviews/<int:pk>/reject/', views.admin_reject_review, name='admin_reject_review'),
    path('reviews/<int:pk>/admin-delete/', views.admin_delete_review, name='admin_delete_review'),
]
