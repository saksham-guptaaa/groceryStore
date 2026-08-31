from django.urls import path
from .views import *

urlpatterns = [
    path('add/', add_product, name='add_product'),
    path('<slug:slug>/delete', delete_product, name='delete_product'),
    path('<slug:slug>/edit/', edit_product, name='edit_product'),
    path('category/<slug:category_slug>/', products_by_category, name='products_by_category'),
    path('search/suggestions/', product_suggestions, name='product_suggestions'),
    path('search/', search_results, name='search_results'),
    path('<slug:slug>/', product_detail, name='product_detail'),
    
]