from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied

def approved_vendor_required(view_func):
    def wrapper(request, *args, **kwargs):
        user = request.user
        if user.is_authenticated and user.role == 'vendor' and user.is_vendor_approved:
            return view_func(request, *args, **kwargs)
        elif user.role == 'vendor' and not user.is_vendor_approved:
            return redirect('vendor_not_approved')  
        raise PermissionDenied
    return wrapper
