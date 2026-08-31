def vendor_profile(request):
    if request.user.is_authenticated and request.user.role == 'vendor':
        try:
            return {'vendor_profile': request.user.vendor_profile}
        except:
            return {'vendor_profile': None}
    return {}