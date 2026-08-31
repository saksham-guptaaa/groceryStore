from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product, Category
from .forms import *
from cart.forms import CartAddForm
from accounts.decorators import approved_vendor_required
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_GET
# Create your views here.

def product_list(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()
    return render(request, 'products/product_list.html', {
        'products': products,
        'categories': categories,
    })

def home(request):
    return product_list(request) 


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    form = CartAddForm()
    return render(request, 'products/product_detail.html', {'product': product, 'form': form})

def products_by_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    products = Product.objects.filter(category=category, available=True)
    return render(request, 'products/product_list.html', {
        'products': products,
        'category': category,
        'categories': Category.objects.all()
    })


@login_required
@approved_vendor_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.vendor = request.user
            product.save()
            return redirect('product_detail', slug=product.slug)
    else:
        form = ProductForm()
    return render(request, 'products/add_product.html', {'form': form})




@login_required
@approved_vendor_required
def edit_product(request, slug):
    product = get_object_or_404(Product, slug=slug)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)

    if form.is_valid():
        form.save()
        messages.success(request, "Product updated successfully.")
        return redirect('product_detail', slug=product.slug)

    return render(request, 'products/edit_product.html', {'form': form, 'product': product})


@login_required
@approved_vendor_required
def delete_product(request, slug):
    product = get_object_or_404(Product, slug=slug)

    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted successfully.")
        return redirect('home')

    return render(request, 'products/delete_product.html', {'product': product})

@require_GET
def product_suggestions(request):
    query = request.GET.get('term', '')
    results = []

    if query:
        products = Product.objects.filter(name__icontains=query)[:10]
        results = [product.name for product in products]

    return JsonResponse(results, safe=False)

def search_results(request):
    query = request.GET.get('q')
    products = Product.objects.filter(name__icontains=query) if query else []
    return render(request, 'products/search_results.html', {'products': products, 'query': query})

