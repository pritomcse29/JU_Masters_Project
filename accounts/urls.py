from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import RegisterView, MeView, AdminOnlyView, ProfileView, ThrottledLoginView

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', ThrottledLoginView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
    path('me/', MeView.as_view()),
    path('admin-only/', AdminOnlyView.as_view()),
    path('profile/', ProfileView.as_view()),
]