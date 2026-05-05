from rest_framework import serializers
from django.contrib.auth.models import User
from .models import ShortenedURL, Click


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2')

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


class ShortenURLSerializer(serializers.ModelSerializer):
    short_url = serializers.SerializerMethodField()

    class Meta:
        model = ShortenedURL
        fields = ('id', 'original_url', 'short_code', 'title', 'created_at', 'short_url')
        read_only_fields = ('short_code', 'created_at', 'short_url')

    def get_short_url(self, obj):
        from django.conf import settings
        return f"{settings.BASE_URL}/{obj.short_code}/"


class URLCreateSerializer(serializers.Serializer):
    url = serializers.URLField(max_length=2048)
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    custom_code = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
        help_text="Optional custom short code (alphanumeric + hyphens)"
    )

    def validate_custom_code(self, value):
        if value:
            import re
            if not re.match(r'^[a-zA-Z0-9\-_]+$', value):
                raise serializers.ValidationError(
                    "Custom code may only contain letters, digits, hyphens, and underscores."
                )
            if ShortenedURL.objects.filter(short_code=value).exists():
                raise serializers.ValidationError("This custom code is already taken.")
        return value


class DailyBreakdownSerializer(serializers.Serializer):
    date = serializers.DateField()
    count = serializers.IntegerField()


class TopReferrerSerializer(serializers.Serializer):
    referrer = serializers.CharField(allow_null=True)
    count = serializers.IntegerField()


class StatsSerializer(serializers.Serializer):
    short_code = serializers.CharField()
    original_url = serializers.URLField()
    title = serializers.CharField()
    created_at = serializers.DateTimeField()
    short_url = serializers.CharField()
    total_clicks = serializers.IntegerField()
    unique_ips = serializers.IntegerField()
    top_referrers = TopReferrerSerializer(many=True)
    daily_breakdown = DailyBreakdownSerializer(many=True)


class MyLinkSerializer(serializers.ModelSerializer):
    short_url = serializers.SerializerMethodField()
    total_clicks = serializers.SerializerMethodField()

    class Meta:
        model = ShortenedURL
        fields = ('id', 'original_url', 'short_code', 'title', 'created_at', 'short_url', 'total_clicks')

    def get_short_url(self, obj):
        from django.conf import settings
        return f"{settings.BASE_URL}/{obj.short_code}/"

    def get_total_clicks(self, obj):
        if hasattr(obj, 'click_count'):
            return obj.click_count
        return obj.clicks.count()
