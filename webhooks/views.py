from django.db import IntegrityError
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Subscriber, Event
from .serializers import (
    SubscriberSerializer,
    SubscriberCreateSerializer,
    EventSerializer,
)
from .tasks import deliver_event_task

class SubscriberListCreateView(generics.ListCreateAPIView):
    queryset = Subscriber.objects.all().order_by("id")

    def get_serializer_class(self):
        if getattr(self.request, "method", None) == "POST":
            return SubscriberCreateSerializer
        return SubscriberSerializer
class EventListCreateView(generics.ListCreateAPIView):
    queryset = Event.objects.all().order_by("id")
    serializer_class = EventSerializer

    def create(self, request, *args, **kwargs):
        key = request.data.get("idempotency_key")

        if key:
            existing = Event.objects.filter(idempotency_key=key).first()
            if existing:
                return Response(self.get_serializer(existing).data, status=status.HTTP_200_OK)

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        event = serializer.save()
        deliver_event_task.delay(event.id)

class FailedEventListView(generics.ListAPIView):
    serializer_class = EventSerializer

    def get_queryset(self):
        # events with at least one failed attempt and no successful attempt
        return (
            Event.objects.filter(attempts__success=False)
            .exclude(attempts__success=True)
            .distinct()
            .order_by("id")
        )

class ReplayEventView(APIView):
    def post(self, request, pk):
        try:
            event = Event.objects.get(pk=pk)
        except Event.DoesNotExist:
            return Response({"detail": "Event not found."}, status=status.HTTP_404_NOT_FOUND)

        deliver_event_task.delay(event.id)
        return Response(
            {"detail": f"Replay queued for event {event.id}"},
            status=status.HTTP_202_ACCEPTED,
        )