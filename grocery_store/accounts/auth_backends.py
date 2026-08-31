from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from .models import *

User = get_user_model()

class EmailOrPhoneBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            if '@' in username:
                user = CustomUser.objects.get(email=username)
            else:
                user = CustomUser.objects.get(phone_number=username)
        except CustomUser.DoesNotExist:
            return None

        if user.check_password(password):
            return user
        return None
