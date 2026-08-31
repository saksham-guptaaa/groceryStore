from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import CustomUser, VendorProfile, UserAddress

# Signup Form
class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 rounded-md bg-gray-700 text-white border border-gray-600',
            'placeholder': 'Enter password'
        })
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 rounded-md bg-gray-700 text-white border border-gray-600',
            'placeholder': 'Confirm password'
        })
    )

    class Meta:
        model = CustomUser
        fields = ['email', 'phone_number', 'full_name']
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2 rounded-md bg-gray-700 text-white border border-gray-600',
                'placeholder': 'Enter email'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 rounded-md bg-gray-700 text-white border border-gray-600',
                'placeholder': 'Enter phone number'
            }),
            'full_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 rounded-md bg-gray-700 text-white border border-gray-600',
                'placeholder': 'Enter email'
            }),

        }

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

# Login Form
class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Email or Phone',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 rounded-md bg-gray-700 text-white border border-gray-600 placeholder-gray-400',
            'placeholder': 'Enter email or phone number'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 rounded-md bg-gray-700 text-white border border-gray-600 placeholder-gray-400',
            'placeholder': 'Enter your password'
        })
    )

# Vendor Profile Form
class VendorProfileForm(forms.ModelForm):
    class Meta:
        model = VendorProfile
        fields = ['shop_name', 'shipping_price', 'logo', 'description']
        widgets = {
            'shop_name': forms.TextInput(attrs={'class': 'form-input'}),
            'shipping_price': forms.NumberInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 3}),
        }

# User Profile Edit Form
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['email', 'phone_number', 'full_name']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-input'}),
            'full_name': forms.TextInput(attrs={'class': 'form-input'}),
        }

# User Address Form (Full Address Breakdown)
class UserAddressForm(forms.ModelForm):
    class Meta:
        model = UserAddress
        exclude = ['user']
        widgets = {
            'name' :forms.TextInput(attrs={'class': 'form-input'}),
            'phone_number' :forms.TextInput(attrs={'class': 'form-input'}),
            'label': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Home, Office'}),
            'house_number': forms.TextInput(attrs={'class': 'form-input'}),
            'street_area': forms.TextInput(attrs={'class': 'form-input'}),
            'landmark': forms.TextInput(attrs={'class': 'form-input'}),
            'city': forms.TextInput(attrs={'class': 'form-input'}),
            'state': forms.TextInput(attrs={'class': 'form-input'}),
            'pincode': forms.TextInput(attrs={'class': 'form-input'}),
        }

class VendorPersonalInfoForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['full_name', 'email', 'phone_number']


class ShopDetailsForm(forms.ModelForm):
    class Meta:
        model = VendorProfile
        fields = ['shop_name', 'shop_address', 'city', 'shipping_price', 'logo', 'description']