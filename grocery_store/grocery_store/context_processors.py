from accounts.models import VendorProfile

def default_vendor(request):
    return {
        'default_vendor': VendorProfile.objects.first()
    }
