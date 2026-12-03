from django.urls import path
from .views import EventListCreateView, SubscriberListCreateView

urlpatterns = [
    path("subscribers/", SubscriberListCreateView.as_view()),
    path("events/", EventListCreateView.as_view()),
]