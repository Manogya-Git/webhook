from rest_framework import serializers
from .models import Subscriber, Event, DeliveryAttempt

class SubscriberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscriber
        fields = ["id", "name", "url", "secret", "created_at"]
        read_only_fields = ["secret"]

class DeliveryAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryAttempt
        fields = ["id", "subscriber", "success", "status_code", "error", "attempted_at"]

class EventSerializer(serializers.ModelSerializer):
    attempts = DeliveryAttemptSerializer(many=True, read_only=True)

    class Meta:
        model = Event
        fields = ["id", "event_type", "payload", "idempotency_key", "created_at", "attempts"]
        extra_kwargs = {"idempotency_key": {"validators": []}}