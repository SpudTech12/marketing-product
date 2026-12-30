# Views handling authentication, dashboards, products, campaigns, ads, and leads
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from .models import User, Product, Campaign, Ad, AdPerformance, Lead, Review
from .forms import (RegisterForm, ProfileForm, ProductForm, CampaignForm, AdForm,
                    LeadForm, ReviewForm, AdminCreateForm, AdminRoleForm)


def admin_required(view):
    """Allow access only to authenticated administrators (server-side check)."""
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'admin':
            raise PermissionDenied('You do not have permission to perform this action.')
        return view(request, *args, **kwargs)
    return wrapper


def home(request):
    """Handle home operation."""
    products = Product.objects.filter(status='active')[:8]
    return render(request, 'core/home.html', {'products': products})


def how_it_works(request):
    """Display the How It Works page explaining the system's functionality."""
    return render(request, 'core/how_it_works.html')


def our_story(request):
    """Display the Our Story page explaining the company's mission and values."""
    return render(request, 'core/our_story.html')


def register(request):
    """Handle register operation."""
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    """Handle login_view operation."""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            if not user.is_active:
                messages.error(request, 'This account has been deactivated. Contact an administrator.')
            else:
                login(request, user)
                return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'core/login.html')


def logout_view(request):
    """Handle logout_view operation."""
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    """Handle dashboard operation."""
    user = request.user
    if user.role == 'admin':
        from django.db.models import Avg
        total_reviews = Review.objects.count()
        avg_rating = Review.objects.filter(status='approved').aggregate(avg=Avg('rating'))['avg']
        pending_reviews = Review.objects.filter(status='pending').count()
        ctx = {
            'total_users': User.objects.count(),
            'total_products': Product.objects.count(),
            'total_campaigns': Campaign.objects.count(),
            'total_leads': Lead.objects.count(),
            'total_reviews': total_reviews,
            'avg_rating': round(avg_rating, 1) if avg_rating else 0,
            'pending_reviews': pending_reviews,
        }
        return render(request, 'core/admin_dashboard.html', ctx)
    if user.role == 'advertiser':
        products = Product.objects.filter(advertiser=user)
        campaigns = Campaign.objects.filter(advertiser=user)
        leads = Lead.objects.filter(advertiser=user)
        performances = AdPerformance.objects.filter(ad__campaign__advertiser=user)
        totals = performances.aggregate(
            views=Sum('views'), clicks=Sum('clicks'), leads=Sum('leads'), spend=Sum('spend')
        )
        daily = performances.values('date').annotate(clicks=Sum('clicks')).order_by('date')[:14]
        top_ads = Ad.objects.filter(campaign__advertiser=user).annotate(
            clicks=Sum('performances__clicks')).order_by('-clicks')[:5]
        all_ads = Ad.objects.filter(campaign__advertiser=user).select_related('campaign', 'product').order_by('-created_at')
        user_review = Review.objects.filter(user=user).first()
        approved_reviews = Review.objects.filter(status='approved')[:5]
        ctx = {
            'products': products, 'campaigns': campaigns, 'leads': leads,
            'totals': totals, 'daily': list(daily), 'top_ads': top_ads,
            'all_ads': all_ads,
            'user_review': user_review, 'approved_reviews': approved_reviews,
        }
        return render(request, 'core/advertiser_dashboard.html', ctx)
    products = Product.objects.all()
    user_review = Review.objects.filter(user=user).first()
    approved_reviews = Review.objects.filter(status='approved')[:5]
    return render(request, 'core/customer_dashboard.html', {'products': products, 'user_review': user_review, 'approved_reviews': approved_reviews})


@login_required
def profile(request):
    """Handle profile operation."""
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'core/profile.html', {'form': form})


# Products
def product_list(request):
    """Handle product_list operation."""
    products = Product.objects.filter(status='active')
    q = request.GET.get('q')
    cat = request.GET.get('category')
    if q:
        products = products.filter(name__icontains=q)
    if cat:
        products = products.filter(category=cat)
    return render(request, 'core/product_list.html', {'products': products})


def product_detail(request, pk):
    """Handle product_detail operation."""
    product = get_object_or_404(Product, pk=pk)
    if product.status != 'active' and product.advertiser != request.user and request.user.role not in ('admin', 'ad_approver'):
        messages.error(request, 'This product is not available.')
        return redirect('product_list')
    return render(request, 'core/product_detail.html', {'product': product})


@login_required
def product_create(request):
    """Handle product_create operation."""
    if request.user.role not in ('advertiser', 'admin'):
        return redirect('dashboard')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            p = form.save(commit=False)
            p.advertiser = request.user
            p.status = 'pending_review'
            try:
                p.save()
            except Exception as e:
                messages.error(request, 'Image upload failed. Please check your image and try again. If the problem persists, contact support.')
                return render(request, 'core/product_form.html', {'form': form, 'product': getattr(p, 'pk', None)})
            messages.success(request, 'Product submitted for review. It will be visible once approved.')
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'core/product_form.html', {'form': form})


@login_required
def product_update(request, pk):
    """Handle product_update operation."""
    product = get_object_or_404(Product, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            p = form.save(commit=False)
            if p.status == 'rejected':
                p.status = 'pending_review'
                p.rejection_reason = ''
            try:
                p.save()
            except Exception:
                messages.error(request, 'Image upload failed. Please check your image and try again. If the problem persists, contact support.')
                return render(request, 'core/product_form.html', {'form': form, 'product': product})
            messages.success(request, 'Product updated and submitted for review.')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'core/product_form.html', {'form': form, 'product': product})


@login_required
def product_delete(request, pk):
    """Handle product_delete operation."""
    if request.user.role in ('admin', 'ad_approver'):
        product = get_object_or_404(Product, pk=pk)
    else:
        product = get_object_or_404(Product, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        # Remove associated image from storage (Cloudinary/local) safely
        if product.image:
            try:
                product.image.delete(save=False)
            except Exception:
                pass
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully.')
        return redirect('product_list')
    return render(request, 'core/product_confirm_delete.html', {'product': product})


# Campaigns
@login_required
def campaign_list(request):
    """Handle campaign_list operation."""
    campaigns = Campaign.objects.filter(advertiser=request.user)
    return render(request, 'core/campaign_list.html', {'campaigns': campaigns})


@login_required
def campaign_create(request):
    """Handle campaign_create operation."""
    if request.user.role not in ('advertiser', 'admin'):
        return redirect('dashboard')
    if request.method == 'POST':
        form = CampaignForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.advertiser = request.user
            c.save()
            return redirect('campaign_list')
    else:
        form = CampaignForm()
    return render(request, 'core/campaign_form.html', {'form': form})


@login_required
def campaign_detail(request, pk):
    """Handle campaign_detail operation."""
    if request.user.role in ('admin', 'ad_approver'):
        campaign = get_object_or_404(Campaign, pk=pk)
    else:
        campaign = get_object_or_404(Campaign, pk=pk, advertiser=request.user)
    return render(request, 'core/campaign_detail.html', {'campaign': campaign})


@login_required
def campaign_update(request, pk):
    """Handle campaign_update operation."""
    campaign = get_object_or_404(Campaign, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        form = CampaignForm(request.POST, instance=campaign)
        if form.is_valid():
            form.save()
            return redirect('campaign_list')
    else:
        form = CampaignForm(instance=campaign)
    return render(request, 'core/campaign_form.html', {'form': form})


@login_required
def campaign_delete(request, pk):
    """Handle campaign_delete operation."""
    campaign = get_object_or_404(Campaign, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        campaign.delete()
        return redirect('campaign_list')
    return render(request, 'core/campaign_confirm_delete.html', {'campaign': campaign})


# Ads
@login_required
def ad_create(request, campaign_pk):
    """Handle ad_create operation."""
    campaign = get_object_or_404(Campaign, pk=campaign_pk, advertiser=request.user)
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.campaign = campaign
            try:
                ad.save()
            except Exception:
                messages.error(request, 'Image upload failed. Please check your image and try again. If the problem persists, contact support.')
                return render(request, 'core/ad_form.html', {'form': form, 'campaign': campaign})
            return redirect('campaign_detail', pk=campaign.pk)
    else:
        form = AdForm()
    return render(request, 'core/ad_form.html', {'form': form, 'campaign': campaign})


@login_required
def ad_preview(request, pk):
    """Handle ad_preview operation."""
    ad = get_object_or_404(Ad, pk=pk)
    if request.user.role not in ('admin', 'ad_approver') and ad.campaign.advertiser != request.user:
        messages.error(request, 'You do not have permission to view this ad.')
        return redirect('dashboard')
    return render(request, 'core/ad_preview.html', {'ad': ad})


# Leads
@login_required
def lead_list(request):
    """Handle lead_list operation."""
    leads = Lead.objects.filter(advertiser=request.user)
    return render(request, 'core/lead_list.html', {'leads': leads})


@login_required
def lead_update_status(request, pk):
    """Handle lead_update_status operation."""
    lead = get_object_or_404(Lead, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        lead.status = request.POST.get('status', lead.status)
        lead.save()
    return redirect('lead_list')


def express_interest(request, product_pk):
    """Handle express_interest operation."""
    product = get_object_or_404(Product, pk=product_pk)
    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.product = product
            lead.advertiser = product.advertiser
            if request.user.is_authenticated:
                lead.customer = request.user
            lead.save()
            messages.success(request, 'Interest recorded!')
            return redirect('product_detail', pk=product.pk)
    else:
        form = LeadForm()
    return render(request, 'core/express_interest.html', {'form': form, 'product': product})


# Admin
@admin_required
def admin_users(request):
    """List/manage users with search and filtering (administrators only)."""
    users = User.objects.all()
    q = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')

    if q:
        users = users.filter(Q(username__icontains=q) | Q(email__icontains=q) | Q(name__icontains=q))
    if role_filter:
        users = users.filter(role=role_filter)
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)

    return render(request, 'core/admin_users.html', {
        'users': users,
        'q': q,
        'role_filter': role_filter,
        'status_filter': status_filter,
        'role_choices': User.ROLE_CHOICES,
    })


@admin_required
def admin_create_user(request):
    """Create a new account (optionally as Administrator) - administrators only."""
    if request.method == 'POST':
        form = AdminCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully.')
            return redirect('admin_users')
    else:
        form = AdminCreateForm()
    return render(request, 'core/admin_create_user.html', {'form': form})


@admin_required
def admin_edit_role(request, pk):
    """Change a user's role - administrators only."""
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = AdminRoleForm(request.POST)
        if form.is_valid():
            new_role = form.cleaned_data['role']
            # Protect the last active administrator from being demoted/removed of admin role
            if user.role == 'admin' and new_role != 'admin':
                admins = User.objects.filter(role='admin', is_active=True).exclude(pk=request.user.pk)
                if User.objects.filter(role='admin', is_active=True).count() <= 1:
                    messages.error(request, 'At least one active administrator must remain.')
                    return redirect('admin_users')
            user.role = new_role
            user.save()
            messages.success(request, f'Role updated for {user.username}.')
            return redirect('admin_users')
    else:
        form = AdminRoleForm(initial={'role': user.role})
    return render(request, 'core/admin_edit_role.html', {'form': form, 'user': user})


@admin_required
def admin_toggle_active(request, pk):
    """Activate or deactivate a user account - administrators only."""
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        if user.pk == request.user.pk:
            messages.error(request, 'You cannot deactivate your own account.')
            return redirect('admin_users')
        user.is_active = not user.is_active
        user.save()
        state = 'activated' if user.is_active else 'deactivated'
        messages.success(request, f'User {user.username} {state}.')
        return redirect('admin_users')
    return redirect('admin_users')


@admin_required
def admin_delete_user(request, pk):
    """Delete a user account after confirmation - administrators only."""
    user = get_object_or_404(User, pk=pk)
    if user.pk == request.user.pk:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('admin_users')
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} deleted.')
        return redirect('admin_users')
    return render(request, 'core/admin_delete_user.html', {'user': user})


def track_click(request, ad_pk):
    """Handle track_click operation."""
    ad = get_object_or_404(Ad, pk=ad_pk)
    today = timezone.now().date()
    perf, _ = AdPerformance.objects.get_or_create(ad=ad, date=today)
    perf.clicks += 1
    perf.save()
    if ad.destination_link:
        return redirect(ad.destination_link)
    return redirect('home')


def track_view(request, ad_pk):
    """Handle track_view operation."""
    ad = get_object_or_404(Ad, pk=ad_pk)
    today = timezone.now().date()
    perf, _ = AdPerformance.objects.get_or_create(ad=ad, date=today)
    perf.views += 1
    perf.save()
    return redirect('home')

@login_required
def pending_ads(request):
    """Handle pending_ads operation."""
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    ads = Ad.objects.filter(status='pending')
    return render(request, 'core/pending_ads.html', {'ads': ads})

@login_required
def approve_ad(request, pk):
    """Handle approve_ad operation."""
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    ad = get_object_or_404(Ad, pk=pk)
    ad.status = 'approved'
    ad.approved_by = request.user
    ad.save()
    messages.success(request, 'Ad approved.')
    return redirect('pending_ads')

@login_required
def reject_ad(request, pk):
    """Handle reject_ad operation."""
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    ad = get_object_or_404(Ad, pk=pk)
    ad.status = 'rejected'
    ad.save()
    messages.success(request, 'Ad rejected.')
    return redirect('pending_ads')

@login_required
def ad_delete(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    allowed = request.user.role in ('admin', 'ad_approver') or (request.user.role == 'advertiser' and ad.campaign.advertiser == request.user)
    if not allowed:
        messages.error(request, 'You do not have permission to delete this advertisement.')
        return redirect('dashboard')
    if request.method == 'POST':
        # Remove associated media from storage (Cloudinary/local) safely
        if ad.media:
            try:
                ad.media.delete(save=False)
            except Exception:
                pass
        campaign_pk = ad.campaign.pk
        ad.delete()
        messages.success(request, 'Advertisement deleted successfully.')
        return redirect('campaign_detail', pk=campaign_pk)
    return render(request, 'core/ad_confirm_delete.html', {'ad': ad})


@login_required
def ad_update(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    if request.user.role not in ('admin', 'ad_approver') and ad.campaign.advertiser != request.user:
        messages.error(request, 'You do not have permission to update this ad.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES, instance=ad)
        if form.is_valid():
            try:
                form.save()
            except Exception:
                messages.error(request, 'Image upload failed. Please check your image and try again. If the problem persists, contact support.')
                return render(request, 'core/ad_form.html', {'form': form, 'campaign': ad.campaign})
            messages.success(request, 'Ad updated.')
            return redirect('campaign_detail', pk=ad.campaign.pk)
    else:
        form = AdForm(instance=ad)
    return render(request, 'core/ad_form.html', {'form': form})

@login_required
def pending_products(request):
    """Handle pending_products operation."""
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    products = Product.objects.filter(status='pending_review').select_related('advertiser')
    return render(request, 'core/pending_products.html', {'products': products})

@login_required
def approve_product(request, pk):
    """Handle approve_product operation."""
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    product = get_object_or_404(Product, pk=pk)
    product.status = 'active'
    product.approved_by = request.user
    product.approved_at = timezone.now()
    product.save()
    messages.success(request, 'Product approved.')
    return redirect('pending_products')

@login_required
def reject_product(request, pk):
    """Handle reject_product operation."""
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.status = 'rejected'
        product.rejection_reason = request.POST.get('rejection_reason', '')
        product.save()
        messages.success(request, 'Product rejected.')
        return redirect('pending_products')
    return render(request, 'core/reject_product.html', {'product': product})


# Reviews
@login_required
def review_submit(request):
    """Submit or update the logged-in user's review."""
    existing = Review.objects.filter(user=request.user).first()
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=existing)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            if existing is None:
                review.status = 'pending'
            review.save()
            messages.success(request, 'Thank you! Your review has been submitted for review.')
            return redirect('review_list')
    else:
        form = ReviewForm(instance=existing)
    return render(request, 'core/review_form.html', {'form': form, 'existing': existing})


@login_required
def review_edit(request, pk):
    """Edit the logged-in user's own review."""
    review = get_object_or_404(Review, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your review has been updated.')
            return redirect('review_list')
    else:
        form = ReviewForm(instance=review)
    return render(request, 'core/review_form.html', {'form': form, 'review': review})


@login_required
def review_delete(request, pk):
    """Delete the logged-in user's own review."""
    review = get_object_or_404(Review, pk=pk, user=request.user)
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Your review has been deleted.')
        return redirect('review_list')
    return render(request, 'core/review_confirm_delete.html', {'review': review})


def review_list(request):
    """Display approved reviews and the submission form."""
    user_review = None
    if request.user.is_authenticated:
        user_review = Review.objects.filter(user=request.user).first()
    reviews = Review.objects.filter(status='approved').select_related('user')
    return render(request, 'core/review_list.html', {
        'reviews': reviews,
        'user_review': user_review,
        'total_reviews': reviews.count(),
        'avg_rating': round(
            reviews.aggregate(Avg('rating'))['rating__avg'] or 0, 1
        ) if reviews else 0,
    })


@login_required
def admin_reviews(request):
    """Admin view to manage all reviews."""
    if request.user.role not in ('admin', 'ad_approver'):
        return redirect('dashboard')
    reviews = Review.objects.all().select_related('user')
    role_filter = request.GET.get('role')
    status_filter = request.GET.get('status')
    if role_filter:
        reviews = reviews.filter(user__role=role_filter)
    if status_filter:
        reviews = reviews.filter(status=status_filter)
    from django.db.models import Avg
    stats = {
        'total': Review.objects.count(),
        'approved': Review.objects.filter(status='approved').count(),
        'pending': Review.objects.filter(status='pending').count(),
        'rejected': Review.objects.filter(status='rejected').count(),
        'avg_rating': round(
            Review.objects.filter(status='approved').aggregate(avg=Avg('rating'))['avg'] or 0, 1
        ),
    }
    return render(request, 'core/admin_reviews.html', {
        'reviews': reviews,
        'stats': stats,
        'role_filter': role_filter or '',
        'status_filter': status_filter or '',
    })


@login_required
def admin_approve_review(request, pk):
    """Approve a review (admin/ad_approver)."""
    if request.user.role not in ('admin', 'ad_approver'):
        return redirect('dashboard')
    review = get_object_or_404(Review, pk=pk)
    review.status = 'approved'
    review.save()
    messages.success(request, 'Review approved.')
    return redirect('admin_reviews')


@login_required
def admin_reject_review(request, pk):
    """Reject a review (admin/ad_approver)."""
    if request.user.role not in ('admin', 'ad_approver'):
        return redirect('dashboard')
    review = get_object_or_404(Review, pk=pk)
    review.status = 'rejected'
    review.save()
    messages.success(request, 'Review rejected.')
    return redirect('admin_reviews')


@login_required
def admin_delete_review(request, pk):
    """Delete a review (admin/ad_approver)."""
    if request.user.role not in ('admin', 'ad_approver'):
        return redirect('dashboard')
    review = get_object_or_404(Review, pk=pk)
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Review deleted.')
        return redirect('admin_reviews')
    return render(request, 'core/review_confirm_delete.html', {'review': review, 'admin': True})
