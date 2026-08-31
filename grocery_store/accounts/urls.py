from django.urls import path
from django.contrib.auth import views as auth_views
from .views import *

urlpatterns = [
    path('signup/', signup_view, name='signup'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),
    path('vendor/signup/', vendor_signup_view, name='vendor_signup'),
    path('vendor/dashboard/', vendor_dashboard, name='vendor_dashboard'),
    path('vendor/not_approved/', vendor_not_approved, name = 'vendor_not_approved'),
    path('vendor/edit/personal/', edit_personal_info, name='edit_personal_info'),
    path('vendor/edit/shop/', edit_shop_info, name='edit_shop_info'),
    path('password/change/', auth_views.PasswordChangeView.as_view(template_name='accounts/change_password.html'), name='password_change'),
    path('password/change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='accounts/change_done.html'), name='password_change_done'),
    path('password/reset/', auth_views.PasswordResetView.as_view(template_name='accounts/reset_password.html'), name='password_reset'),
    path('password/reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='accounts/reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='accounts/reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='accounts/reset_complete.html'), name='password_reset_complete'),
    path('address/add/', add_address, name='add_address'),
    path('address/<int:pk>/edit/', edit_address, name='edit_address'),
    path('address/<int:pk>/delete/', delete_address, name='delete_address'),
    path('address/<int:pk>/set-default/', set_default_address, name='set_default_address'),
]