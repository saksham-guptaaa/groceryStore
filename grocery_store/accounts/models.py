from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.conf import settings

# Custom user manager
class CustomUserManager(BaseUserManager):
    def create_user(self, email, phone_number, password=None):
        if not email and not phone_number:
            raise ValueError("User must have an email or phone number")
        email = self.normalize_email(email)
        user = self.model(email=email, phone_number=phone_number)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, phone_number, password):
        user = self.create_user(email, phone_number, password)
        user.is_superuser = True
        user.is_staff = True
        user.save(using=self._db)
        return user


# Custom user model
class CustomUser(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('vendor', 'Vendor'),
    )

    email = models.EmailField(unique=True, null=True, blank=True)
    phone_number = models.CharField(max_length=15, unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=50, null=True, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    is_vendor_approved = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['phone_number', 'full_name']

    def __str__(self):
        return self.email or self.phone_number

    @property
    def is_vendor(self):
        return self.role == 'vendor'

    @property
    def vendor_profile_or_none(self):
        if self.is_vendor and hasattr(self, 'vendor_profile'):
            return self.vendor_profile
        return None


# Vendor Profile Model (separate model for vendor-specific data)
class VendorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vendor_profile')
    shop_name = models.CharField(max_length=100)
    shop_address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    shipping_price = models.DecimalField(max_digits=6, decimal_places=2, default=50.00)
    logo = models.ImageField(upload_to='vendor_logos/', null=True, blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.shop_name
    

class UserAddress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='addresses')
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=10, blank=True, null=True)
    label = models.CharField(max_length=50, default='Home')  # Home, Work, etc.
    house_number = models.CharField(max_length=20)
    street_area = models.CharField(max_length=100)
    landmark = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    pincode = models.CharField(max_length=10)
    is_default = models.BooleanField(default=False)

    def get_full_address(self):
       return (
    f"Name: {self.name}\n"
    f"Address: {self.label} - {self.house_number}, {self.street_area}, {self.landmark}, {self.city}, {self.pincode}\n"
    f"Phone Number: {self.phone_number}"
)

    def __str__(self):
        return (
    f"Name: {self.name}\n"
    f"Address: {self.label} - {self.house_number}, {self.street_area}, {self.landmark}, {self.city}, {self.pincode}\n"
    f"Phone Number: {self.phone_number}"
)
