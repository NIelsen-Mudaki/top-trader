from django.urls import path

from rest_framework_simplejwt.views import TokenVerifyView
from .views import (
    UserRegistrationView, UserLoginView, UserLogoutView, UserLogoutAllView,
    UserProfileView, ChangePasswordView, CustomTokenRefreshView
)
from .tokens import CustomTokenObtainPairView

urlpatterns = [

    #user authentication endpoints
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('logout-all/', UserLogoutAllView.as_view(), name='logout_all'),

    #user profile management endpoints
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
]