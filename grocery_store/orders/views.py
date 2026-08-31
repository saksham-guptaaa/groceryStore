from django.shortcuts import redirect, render, get_object_or_404
from django.utils.dateparse import parse_date
from django.db.models import Sum
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from accounts.decorators import approved_vendor_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from cart.models import CartItem
from .models import *
from accounts.models import UserAddress
from decimal import Decimal
from collections import defaultdict


# Create your views here.


@login_required
def checkout(request):
    user = request.user
    cart_items = CartItem.objects.filter(user=user)

    if not cart_items.exists():
        return redirect('view_cart')

    addresses = user.addresses.all()
    default_address = addresses.filter(is_default=True).first()

    if request.method == 'POST':
        shipping_address_id = request.POST.get('shipping_address')
        shipping_address = get_object_or_404(UserAddress, id=shipping_address_id, user=user)
        phone_number = request.POST.get('phone_number')
        if phone_number:
            shipping_address.phone_number = phone_number
            shipping_address.save()
        payment_method = request.POST.get('payment_method')

        # Group cart items by vendor
        vendor_items = {}
        for item in cart_items:
            vendor = item.product.vendor
            vendor_items.setdefault(vendor, []).append(item)

        for vendor, items in vendor_items.items():
            product_total = sum(item.product.get_final_price() * item.weight for item in items)
            shipping = vendor.vendor_profile.shipping_price if hasattr(vendor, 'vendor_profile') else 0
            total = product_total + shipping

            # Create order
            order = Order.objects.create(
                user=user,
                total_price=total,
                shipping_address=shipping_address,
                payment_method=payment_method,
                status='PENDING',
            )

            # Add items to order
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    weight=item.weight,
                    price_per_kg=item.product.get_final_price()
                )

            # Send email to vendor
            product_lines = "\n".join([
                f"- {item.product.name}: {item.weight}kg × ₹{item.product.get_final_price()} = ₹{item.product.get_final_price() * item.weight:.2f}"
                for item in items
            ])

            vendor_email_subject = "New Order Received"
            vendor_email_message = f"""
Hello {vendor.full_name},

You have received a new order from {user.full_name}.

📦 Order Details:
{product_lines}

🏠 Shipping Address:
{shipping_address}

📞 Customer Phone: {user.phone_number}
📧 Customer Email: {user.email}

💰 Total: ₹{total:.2f}
🛒 Payment Method: {payment_method}

Please process the order from your dashboard.

Thanks,
Your Grocery Store Team
"""

            send_mail(
                vendor_email_subject,
                vendor_email_message,
                settings.DEFAULT_FROM_EMAIL,
                [vendor.email],
                fail_silently=False,
            )

        cart_items.delete()
        return redirect('order_success', order_id=order.id)

    return render(request, 'orders/checkout.html', {
        'cart_items': cart_items,
        'user': user,
        'addresses': addresses,
        'default_address': default_address
    })

@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_success.html', {'order': order})

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/my_orders.html', {'orders': orders})
User = get_user_model()

@login_required
@approved_vendor_required
def vendor_orders(request):
    vendor = request.user

    # Get optional filter values from GET parameters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    user_email = request.GET.get('user_email')

    # Base queryset
    order_items = OrderItem.objects.filter(
        product__vendor=vendor
    ).select_related(
        'order', 'product', 'order__user', 'order__shipping_address'
    ).order_by('-order__created_at')

    # Apply filters if present
    if start_date:
        order_items = order_items.filter(order__created_at__date__gte=parse_date(start_date))
    if end_date:
        order_items = order_items.filter(order__created_at__date__lte=parse_date(end_date))
    if user_email:
        order_items = order_items.filter(order__user__email__icontains=user_email)

    # Group by order
    final_orders = []
    seen_orders = set()

    for item in order_items:
        order = item.order
        if order.id not in seen_orders:
            related_items = order_items.filter(order=order)
            subtotal = sum(i.weight * i.price_per_kg for i in related_items)
            shipping = order.get_shipping_charge_for_vendor(vendor)
            final_orders.append({
                'order': order,
                'items': related_items,
                'total': subtotal + shipping,
                'shipping_charge': shipping,
            })
            seen_orders.add(order.id)

    return render(request, 'orders/vendor_orders.html', {
        'final_orders': final_orders
    })

@login_required
@approved_vendor_required
@require_POST
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Make sure vendor has products in this order
    if not OrderItem.objects.filter(order=order, product__vendor=request.user).exists():
        return redirect('vendor_orders')  # or raise 403

    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
    
    return redirect('vendor_orders')

