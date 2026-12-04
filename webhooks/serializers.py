from rest_framework import serializers
from .models import Subscriber, Event, DeliveryAttempt
from .url_safety import check_url, UnsafeURL

class SubscriberSerializer(serializers.ModelSerializer):
    # used for listing, no secret
    class Meta:
        model = Subscriber
        fields = ["id", "name", "url", "created_at"]

    def validate_url(self, value):
        try:
            check_url(value)
        except UnsafeURL as e:
            raise serializers.ValidationError(str(e))
        return value


class SubscriberCreateSerializer(serializers.ModelSerializer):
    # used only when creating, shows the secret once
    class Meta:
        model = Subscriber
        fields = ["id", "name", "url", "secret", "created_at"]
        read_only_fields = ["secret"]

    def validate_url(self, value):
        try:
            check_url(value)
        except UnsafeURL as e:
            raise serializers.ValidationError(str(e))
        return value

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