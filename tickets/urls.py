from django.urls import path
from .views import IssueTicketView, VerifyTicketView

urlpatterns = [
    path('issue/', IssueTicketView.as_view()),
    path('verify/', VerifyTicketView.as_view()),
]