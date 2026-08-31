from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, get_backends
from django.contrib.auth.decorators import login_required
from accounts.decorators import approved_vendor_required
from products.models import Product 
from django.urls import reverse
from django.db.models import Prefetch
from itertools import groupby
from operator import attrgetter
from orders.models import OrderItem, Order
from .forms import *

# Create your views here.


# UserSignup
def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()

            backend = get_backends()[0]
            user.backend = f"{backend.__module__}.{backend.__class__.__name__}"
            login(request, user)
            return redirect('/')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})

#VendorSignup
def vendor_signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'vendor'
            user.set_password(form.cleaned_data['password1'])
            user.save()
            backend = get_backends()[0]
            user.backend = f"{backend.__module__}.{backend.__class__.__name__}"
            login(request, user)
            return redirect('/')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/vendor_signup.html', {'form': form})

# Login
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.role == 'vendor':
                return redirect(reverse('vendor_dashboard'))
            return redirect('/')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})




# Logout
def logout_view(request):
    logout(request)
    return redirect('/')

#profile
@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')


# VendorDashboard
@login_required
@approved_vendor_required
def vendor_dashboard(request):
    if request.user.role != 'vendor':
        return redirect('home')

    if not request.user.is_vendor_approved:
        return render(request, 'accounts/waiting_approval.html')

    vendor = request.user
    vendor_profile = getattr(vendor, 'vendor_profile', None)
    products = Product.objects.filter(vendor=vendor)

    # Get order items for this vendor’s products
    order_items = OrderItem.objects.select_related('order', 'product', 'order__user', 'order__shipping_address') \
                                   .filter(product__vendor=vendor)

    # Sort and group order items by order
    order_items = sorted(order_items, key=lambda item: item.order.id)
    grouped_orders = groupby(order_items, key=attrgetter('order'))

    return render(request, 'accounts/vendor_dashboard.html', {
        'vendor': vendor,
        'vendor_profile': vendor_profile,
        'products': products,
        'grouped_orders': grouped_orders,
    })

@login_required
def vendor_not_approved(request):
    return render(request, 'accounts/waiting_approval.html')

# Edit Vendor Profile
@login_required
@approved_vendor_required
def edit_personal_info(request):
    if request.method == 'POST':
        form = VendorPersonalInfoForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Personal info updated.")
            return redirect('vendor_dashboard')
    else:
        form = VendorPersonalInfoForm(instance=request.user)

    return render(request, 'accounts/edit_vendor_profile.html', {'form': form})

@login_required
@approved_vendor_required
def edit_shop_info(request):
    profile, _ = VendorProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ShopDetailsForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Shop details updated.")
            return redirect('vendor_dashboard')
    else:
        form = ShopDetailsForm(instance=profile)

    return render(request, 'accounts/edit_shop_info.html', {'form': form})

@login_required
def profile_view(request):
    user = request.user
    orders = Order.objects.filter(user=user).order_by('-created_at')

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileForm(instance=user)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'orders': orders,
    })

@login_required
def add_address(request):
    if request.method == 'POST':
        form = UserAddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            return redirect('profile')
    else:
        form = UserAddressForm()

    return render(request, 'accounts/add_address.html', {'form': form})


@login_required
def edit_address(request, pk):
    address = get_object_or_404(UserAddress, pk=pk, user=request.user)
    if request.method == 'POST':
        form = UserAddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserAddressForm(instance=address)
    return render(request, 'accounts/edit_address.html', {'form': form})

@login_required
def delete_address(request, pk):
    address = get_object_or_404(UserAddress, pk=pk, user=request.user)
    address.delete()
    return redirect('profile')

@login_required
def set_default_address(request, pk):
    user = request.user
    UserAddress.objects.filter(user=user, is_default=True).update(is_default=False)
    address = get_object_or_404(UserAddress, pk=pk, user=user)
    address.is_default = True
    address.save()
    return redirect('profile')

