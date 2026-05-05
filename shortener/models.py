from django.db import models
from django.contrib.auth.models import User


class ShortenedURL(models.Model):
    """Core model — maps a short code to a long URL."""
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='shortened_urls',
    )
    original_url = models.URLField(max_length=2048)
    short_code = models.CharField(max_length=20, unique=True, db_index=True)
    title = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.short_code} → {self.original_url[:60]}"


class Click(models.Model):
    """Each redirect generates one Click row for analytics."""
    url = models.ForeignKey(
        ShortenedURL,
        on_delete=models.CASCADE,
        related_name='clicks',
    )
    clicked_at = models.DateTimeField(auto_now_add=True, db_index=True)
    referrer = models.URLField(max_length=2048, blank=True, null=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    country = models.CharField(max_length=2, blank=True)

    class Meta:
        ordering = ['-clicked_at']
        indexes = [
            models.Index(fields=['url', 'clicked_at']),
            models.Index(fields=['url', 'referrer']),
        ]

    def __str__(self):
        return f"Click on {self.url.short_code} at {self.clicked_at}"
