from django.shortcuts import get_object_or_404
from django.http import HttpResponseRedirect, HttpResponseNotFound
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .models import ShortenedURL, Click
from .serializers import (
    RegisterSerializer,
    URLCreateSerializer,
    ShortenURLSerializer,
    StatsSerializer,
    MyLinkSerializer,
)
from .utils import (
    get_unique_short_code,
    cache_set_url,
    cache_get_url,
    cache_increment_clicks,
    get_client_ip,
)


# ── POST /api/register/ ──────────────────────────────────────────────────────
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Account created successfully.',
            'username': user.username,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)


# ── POST /api/shorten/ ───────────────────────────────────────────────────────
class ShortenURLView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = URLCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        custom_code = data.get('custom_code', '').strip()
        short_code = custom_code if custom_code else get_unique_short_code()

        user = request.user if request.user.is_authenticated else None
        url_obj = ShortenedURL.objects.create(
            user=user,
            original_url=data['url'],
            short_code=short_code,
            title=data.get('title', ''),
        )

        cache_set_url(short_code, data['url'])

        out = ShortenURLSerializer(url_obj)
        return Response(out.data, status=status.HTTP_201_CREATED)


# ── GET /<short_code>/ ───────────────────────────────────────────────────────
class RedirectView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, short_code):
        original_url = cache_get_url(short_code)

        if original_url is None:
            try:
                url_obj = ShortenedURL.objects.get(short_code=short_code, is_active=True)
            except ShortenedURL.DoesNotExist:
                return HttpResponseNotFound(
                    '{"error": "Short URL not found or has been deactivated."}',
                    content_type='application/json',
                )
            original_url = url_obj.original_url
            cache_set_url(short_code, original_url)
        else:
            try:
                url_obj = ShortenedURL.objects.get(short_code=short_code)
            except ShortenedURL.DoesNotExist:
                return HttpResponseNotFound(
                    '{"error": "Short URL not found."}',
                    content_type='application/json',
                )

        Click.objects.create(
            url=url_obj,
            referrer=request.META.get('HTTP_REFERER') or None,
            ip_address=get_client_ip(request) or None,
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
        )

        cache_increment_clicks(short_code)
        return HttpResponseRedirect(original_url)


# ── GET /api/stats/<code>/ ───────────────────────────────────────────────────
class StatsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, short_code):
        url_obj = get_object_or_404(ShortenedURL, short_code=short_code)

        clicks_qs = Click.objects.filter(url=url_obj)
        total = clicks_qs.count()
        unique_ips = clicks_qs.exclude(ip_address=None).values('ip_address').distinct().count()

        top_referrers = (
            clicks_qs
            .values('referrer')
            .annotate(count=Count('id'))
            .order_by('-count')[:10]
        )

        thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
        daily = (
            clicks_qs
            .filter(clicked_at__gte=thirty_days_ago)
            .annotate(date=TruncDate('clicked_at'))
            .values('date')
            .annotate(count=Count('id'))
            .order_by('date')
        )

        from django.conf import settings
        payload = {
            'short_code': url_obj.short_code,
            'original_url': url_obj.original_url,
            'title': url_obj.title,
            'created_at': url_obj.created_at,
            'short_url': f"{settings.BASE_URL}/{url_obj.short_code}/",
            'total_clicks': total,
            'unique_ips': unique_ips,
            'top_referrers': list(top_referrers),
            'daily_breakdown': [{'date': d['date'], 'count': d['count']} for d in daily],
        }

        serializer = StatsSerializer(payload)
        return Response(serializer.data)


# ── GET /api/my-links/ ───────────────────────────────────────────────────────
class MyLinksView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        urls = (
            ShortenedURL.objects
            .filter(user=request.user)
            .annotate(click_count=Count('clicks'))
            .order_by('-created_at')
        )
        serializer = MyLinkSerializer(urls, many=True)
        return Response({
            'count': urls.count(),
            'links': serializer.data,
        })
