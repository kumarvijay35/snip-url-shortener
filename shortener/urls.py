from django.urls import path
from .views import (
    RegisterView,
    ShortenURLView,
    RedirectView,
    StatsView,
    MyLinksView,
)

urlpatterns = [
    # Auth
    path('api/register/', RegisterView.as_view(), name='register'),

    # Core shortener
    path('api/shorten/', ShortenURLView.as_view(), name='shorten'),

    # Analytics
    path('api/stats/<str:short_code>/', StatsView.as_view(), name='stats'),

    # User dashboard
    path('api/my-links/', MyLinksView.as_view(), name='my-links'),

    # Redirect — must be last to avoid catching API routes
    path('<str:short_code>/', RedirectView.as_view(), name='redirect'),
]
