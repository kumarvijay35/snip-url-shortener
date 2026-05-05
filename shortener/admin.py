from django.contrib import admin
from .models import ShortenedURL, Click


@admin.register(ShortenedURL)
class ShortenedURLAdmin(admin.ModelAdmin):
    list_display = ('short_code', 'original_url', 'user', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('short_code', 'original_url', 'user__username')
    readonly_fields = ('created_at',)


@admin.register(Click)
class ClickAdmin(admin.ModelAdmin):
    list_display = ('url', 'clicked_at', 'ip_address', 'referrer')
    list_filter = ('clicked_at',)
    search_fields = ('url__short_code', 'ip_address')
    readonly_fields = ('clicked_at',)
