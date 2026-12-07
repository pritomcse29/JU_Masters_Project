from django.urls import path
from .views import StopListView, BusListView, ScheduleListView, ScheduleDetailView

urlpatterns = [
    path('stops/', StopListView.as_view()),
    path('buses/', BusListView.as_view()),
    path('schedules/', ScheduleListView.as_view()),
    path('schedules/<int:pk>/', ScheduleDetailView.as_view()),
]