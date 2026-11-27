# Forms for user registration, profile, and core entities
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Product, Campaign, Ad, Lead


# Registration form with role selection
class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(choices=User.ROLE_CHOICES)
    name = forms.CharField(max_length=150)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20, required=False)

    class Meta:
        model = User
        fields = ('username', 'name', 'email', 'phone', 'role', 'password1', 'password2')


# Profile update form
class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('name', 'email', 'phone')


# Product CRUD form
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ('name', 'description', 'price', 'category', 'image', 'stock')


# Campaign creation/edit form
class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = ('name', 'budget', 'start_date', 'end_date', 'target_audience', 'platform', 'status')
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


# Ad creative form
class AdForm(forms.ModelForm):
    class Meta:
        model = Ad
        fields = ('product', 'media', 'ad_copy', 'destination_link', 'cta_button')


# Lead capture form
class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ('name', 'phone', 'email')
