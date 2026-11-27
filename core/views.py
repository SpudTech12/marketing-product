# Views handling authentication, dashboards, products, campaigns, ads, and leads
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from .models import User, Product, Campaign, Ad, AdPerformance, Lead
from .forms import RegisterForm, ProfileForm, ProductForm, CampaignForm, AdForm, LeadForm


def home(request):
    products = Product.objects.all()[:8]
    return render(request, 'core/home.html', {'products': products})


def register(request):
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
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'core/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    user = request.user
    if user.role == 'admin':
        ctx = {
            'total_users': User.objects.count(),
            'total_products': Product.objects.count(),
            'total_campaigns': Campaign.objects.count(),
            'total_leads': Lead.objects.count(),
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
        ctx = {
            'products': products, 'campaigns': campaigns, 'leads': leads,
            'totals': totals, 'daily': list(daily), 'top_ads': top_ads,
        }
        return render(request, 'core/advertiser_dashboard.html', ctx)
    products = Product.objects.all()
    return render(request, 'core/customer_dashboard.html', {'products': products})


@login_required
def profile(request):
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
    products = Product.objects.all()
    q = request.GET.get('q')
    cat = request.GET.get('category')
    if q:
        products = products.filter(name__icontains=q)
    if cat:
        products = products.filter(category=cat)
    return render(request, 'core/product_list.html', {'products': products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'core/product_detail.html', {'product': product})


@login_required
def product_create(request):
    if request.user.role != 'advertiser':
        return redirect('dashboard')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            p = form.save(commit=False)
            p.advertiser = request.user
            p.save()
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'core/product_form.html', {'form': form})


@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'core/product_form.html', {'form': form})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        product.delete()
        return redirect('product_list')
    return render(request, 'core/product_confirm_delete.html', {'product': product})


# Campaigns
@login_required
def campaign_list(request):
    campaigns = Campaign.objects.filter(advertiser=request.user)
    return render(request, 'core/campaign_list.html', {'campaigns': campaigns})


@login_required
def campaign_create(request):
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
    campaign = get_object_or_404(Campaign, pk=pk, advertiser=request.user)
    return render(request, 'core/campaign_detail.html', {'campaign': campaign})


@login_required
def campaign_update(request, pk):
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
    campaign = get_object_or_404(Campaign, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        campaign.delete()
        return redirect('campaign_list')
    return render(request, 'core/campaign_confirm_delete.html', {'campaign': campaign})


# Ads
@login_required
def ad_create(request, campaign_pk):
    campaign = get_object_or_404(Campaign, pk=campaign_pk, advertiser=request.user)
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.campaign = campaign
            ad.save()
            return redirect('campaign_detail', pk=campaign.pk)
    else:
        form = AdForm()
    return render(request, 'core/ad_form.html', {'form': form, 'campaign': campaign})


@login_required
def ad_preview(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    return render(request, 'core/ad_preview.html', {'ad': ad})


# Leads
@login_required
def lead_list(request):
    leads = Lead.objects.filter(advertiser=request.user)
    return render(request, 'core/lead_list.html', {'leads': leads})


@login_required
def lead_update_status(request, pk):
    lead = get_object_or_404(Lead, pk=pk, advertiser=request.user)
    if request.method == 'POST':
        lead.status = request.POST.get('status', lead.status)
        lead.save()
    return redirect('lead_list')


def express_interest(request, product_pk):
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
@login_required
def admin_users(request):
    if request.user.role != 'admin':
        return redirect('dashboard')
    users = User.objects.all()
    return render(request, 'core/admin_users.html', {'users': users})


def track_click(request, ad_pk):
    ad = get_object_or_404(Ad, pk=ad_pk)
    today = timezone.now().date()
    perf, _ = AdPerformance.objects.get_or_create(ad=ad, date=today)
    perf.clicks += 1
    perf.save()
    if ad.destination_link:
        return redirect(ad.destination_link)
    return redirect('home')


def track_view(request, ad_pk):
    ad = get_object_or_404(Ad, pk=ad_pk)
    today = timezone.now().date()
    perf, _ = AdPerformance.objects.get_or_create(ad=ad, date=today)
    perf.views += 1
    perf.save()
    return redirect('home')

@login_required
def pending_ads(request):
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    ads = Ad.objects.filter(status='pending')
    return render(request, 'core/pending_ads.html', {'ads': ads})

@login_required
def approve_ad(request, pk):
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
    if request.user.role not in ('admin','ad_approver'):
        return redirect('dashboard')
    ad = get_object_or_404(Ad, pk=pk)
    ad.status = 'rejected'
    ad.save()
    messages.success(request, 'Ad rejected.')
    return redirect('pending_ads')
