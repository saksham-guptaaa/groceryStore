from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from products.models import Product
from .models import CartItem
from .forms import CartAddForm


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    user = request.user

    if request.method == 'POST':
        try:
            custom_weight = request.POST.get('custom_weight')
            basic_weight = request.POST.get('basic_weight')

            # Prefer custom weight if it's filled, else use selected basic weight
            weight = Decimal(custom_weight) if custom_weight else Decimal(basic_weight)
        except (TypeError, ValueError, Decimal.InvalidOperation):
            messages.error(request, "Invalid weight selected.")
            return redirect(request.META.get('HTTP_REFERER', 'product_detail'))

        existing_item = CartItem.objects.filter(user=user, product=product).first()
        if existing_item:
            existing_item.weight += weight
            existing_item.save()
        else:
            CartItem.objects.create(user=user, product=product, weight=weight)

        messages.success(request, "Item added to cart successfully!")
        return redirect(request.META.get('HTTP_REFERER', 'product_detail'))

    return redirect('product_detail', product_id=product.id)


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    return redirect('view_cart')

@login_required
def update_cart(request, item_id):
    if request.method == "POST":
        cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
        new_weight = Decimal(request.POST.get("weight", "1.0"))
        cart_item.weight = new_weight
        cart_item.save()
    return redirect('view_cart')


WEIGHT_CHOICES = ['0.1', '0.25', '0.5', '0.75', '1.0', '2.0']
@login_required
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    subtotal = sum(item.subtotal() for item in cart_items)
    shipping = Decimal('50.00')  
    if subtotal == 0:
        total = 0.0
    else:
        total = subtotal + shipping

    return render(request, 'cart/cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'weight_choices' : WEIGHT_CHOICES
    })
