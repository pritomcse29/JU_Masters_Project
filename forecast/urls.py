from django.urls import path
from .views import PredictView, DashboardView

urlpatterns = [
    path('predict/', PredictView.as_view()),
    path('dashboard/', DashboardView.as_view()),
]