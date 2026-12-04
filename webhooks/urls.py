from django.urls import path
from .views import (
    SubscriberListCreateView,
    EventListCreateView,
    FailedEventListView,
    ReplayEventView,
)

urlpatterns = [
    path("subscribers/", SubscriberListCreateView.as_view()),
    path("events/", EventListCreateView.as_view()),
    path("events/failed/", FailedEventListView.as_view()),
    path("events/<int:pk>/replay/", ReplayEventView.as_view()),
]