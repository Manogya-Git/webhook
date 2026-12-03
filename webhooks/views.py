from rest_framework import generics, status
from rest_framework.response import Response
from .models import Subscriber, Event
from .serializers import SubscriberSerializer, EventSerializer
from .tasks import deliver_event_task

class SubscriberListCreateView(generics.ListCreateAPIView):
    queryset = Subscriber.objects.all().order_by("id")
    serializer_class = SubscriberSerializer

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