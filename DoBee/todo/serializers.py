from rest_framework import serializers

from .models import Todo


class TodoSerializer(serializers.ModelSerializer):
    title = serializers.CharField(max_length=120, trim_whitespace=True)

    class Meta:
        model = Todo
        fields = ["id", "title", "completed", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_title(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Title cannot be empty.")
        return cleaned
