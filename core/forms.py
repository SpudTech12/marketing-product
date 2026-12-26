# Forms for user registration, profile, and core entities
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from PIL import Image
from .models import User, Product, Campaign, Ad, Lead, Review


def validate_image_file(value):
    """Validate uploaded image files for quality and format."""
    if not value:
        return
    
    # Check file size (max 5MB)
    if value.size > 5 * 1024 * 1024:
        raise ValidationError('Image file size must be under 5MB.')
    
    # Check file extension
    valid_extensions = ['.jpg', '.jpeg', '.png', '.webp']
    import os
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in valid_extensions:
        raise ValidationError('Unsupported file format. Use JPG, PNG, or WebP.')
    
    # Validate image can be opened and check dimensions
    try:
        img = Image.open(value)
        img.verify()  # Verify it's a valid image
        value.seek(0)  # Reset file pointer after verify
        img = Image.open(value)
        width, height = img.size
        
        # Minimum dimensions for quality
        if width < 300 or height < 300:
            raise ValidationError('Image dimensions must be at least 300x300 pixels for quality display.')
        
        # Maximum dimensions (prevent extremely large files)
        if width > 4000 or height > 4000:
            raise ValidationError('Image dimensions must not exceed 4000x4000 pixels.')
            
    except Exception as e:
        if 'Image dimensions' in str(e) or 'Image file size' in str(e) or 'Unsupported file format' in str(e):
            raise
        raise ValidationError('Invalid or corrupted image file.')


def validate_strong_password(password):
    """Enforce a strong password policy during registration."""
    import re
    if len(password) < 12:
        raise ValidationError('Password must be at least 12 characters long.')
    if not re.search(r'[A-Z]', password):
        raise ValidationError('Password must include an uppercase letter.')
    if not re.search(r'[a-z]', password):
        raise ValidationError('Password must include a lowercase letter.')
    if not re.search(r'[0-9]', password):
        raise ValidationError('Password must include a number.')
    if not re.search(r'[^A-Za-z0-9]', password):
        raise ValidationError('Password must include a symbol.')
    common = ['password', '123456', 'qwerty', 'admin', 'letmein']
    if any(word in password.lower() for word in common):
        raise ValidationError('Password contains a common, easily guessed word.')


ADMIN_ROLE_CHOICES = (
    ('customer', 'Customer'),
    ('advertiser', 'Advertiser/Business Owner'),
    ('admin', 'Administrator'),
)


# Registration form with selectable customer/advertiser role (no admin self-registration)
class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(choices=[
        ('customer', 'Customer'),
        ('advertiser', 'Advertiser/Business Owner'),
    ], initial='customer')
    name = forms.CharField(max_length=150)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20, required=False)
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        validators=[validate_strong_password],
        help_text='At least 12 characters, with uppercase, lowercase, a number, and a symbol.',
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text='Re-enter your password.',
    )

    class Meta:
        model = User
        fields = ('username', 'name', 'email', 'phone', 'role', 'password1', 'password2')


# Administrator-only account creation (allows choosing admin/advertiser/customer)
class AdminCreateForm(UserCreationForm):
    role = forms.ChoiceField(choices=ADMIN_ROLE_CHOICES)
    name = forms.CharField(max_length=150)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20, required=False)
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        validators=[validate_strong_password],
        help_text='At least 12 characters, with uppercase, lowercase, a number, and a symbol.',
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text='Re-enter your password.',
    )

    class Meta:
        model = User
        fields = ('username', 'name', 'email', 'phone', 'role', 'password1', 'password2')


# Administrator-only role change
class AdminRoleForm(forms.Form):
    role = forms.ChoiceField(choices=ADMIN_ROLE_CHOICES)


# Profile update form
class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('name', 'email', 'phone')


# Product CRUD form
class ProductForm(forms.ModelForm):
    image = forms.ImageField(
        required=False,
        validators=[validate_image_file],
        widget=forms.ClearableFileInput(attrs={
            'accept': 'image/jpeg,image/png,image/webp',
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
        }),
        help_text='Upload a high-quality product image (JPG, PNG, WebP). Minimum 300x300px, max 5MB.'
    )

    class Meta:
        model = Product
        fields = ('name', 'description', 'price', 'category', 'image', 'stock')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500', 'step': '0.01', 'min': '0'}),
            'category': forms.Select(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'stock': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500', 'min': '0'}),
        }


# Campaign creation/edit form
class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = ('name', 'budget', 'start_date', 'end_date', 'target_audience', 'platform', 'status')
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'budget': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500', 'step': '0.01', 'min': '0'}),
            'target_audience': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500', 'rows': 3}),
            'platform': forms.Select(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'status': forms.Select(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
        }


# Ad creative form
class AdForm(forms.ModelForm):
    media = forms.FileField(
        required=False,
        validators=[validate_image_file],
        widget=forms.ClearableFileInput(attrs={
            'accept': 'image/jpeg,image/png,image/webp',
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
        }),
        help_text='Upload ad creative image (JPG, PNG, WebP). Minimum 300x300px, max 5MB.'
    )

    class Meta:
        model = Ad
        fields = ('product', 'media', 'ad_copy', 'destination_link', 'cta_button')
        widgets = {
            'product': forms.Select(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'ad_copy': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500', 'rows': 4}),
            'destination_link': forms.URLInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'cta_button': forms.Select(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
        }


# Lead capture form
class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ('name', 'phone', 'email')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'phone': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
            'email': forms.EmailInput(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}),
        }


# Review submission form
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'rating': forms.Select(
                choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)],
                attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'}
            ),
            'comment': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500', 'rows': 4, 'placeholder': 'Share your opinion, experience, complaint or suggestion...'}),
        }

    def clean_comment(self):
        comment = self.cleaned_data.get('comment', '').strip()
        if not comment:
            raise ValidationError('Please write a comment before submitting.')
        if len(comment) < 10:
            raise ValidationError('Comment must be at least 10 characters long.')
        if len(comment) > 2000:
            raise ValidationError('Comment must not exceed 2000 characters.')
        return comment