from django.urls import path
from .views import register_user, login_user, login_jwt, protected_view
urlpatterns = [
    path('register/', register_user),
    path('login/', login_user),
    path('login-jwt/', login_jwt),
    path('protected/', protected_view),  # 👈 NEW
]
