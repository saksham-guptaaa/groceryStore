from django.urls import path
from .views import *

urlpatterns = [
    path('checkout/', checkout, name='checkout'),
    path('success/<int:order_id>/', order_success, name='order_success'),
    path('my-orders/', my_orders, name='my_orders'),
    path('vendor/orders/', vendor_orders, name='vendor_orders'),
    path('vendor/orders/<int:order_id>/status/', update_order_status, name='update_order_status'),
]