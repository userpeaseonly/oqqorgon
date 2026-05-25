import os

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.conf.urls.i18n import i18n_patterns
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    # Language switching (must be outside i18n_patterns)
    path('i18n/', include('django.conf.urls.i18n')),

    # Admin (outside i18n_patterns — keep at /admin/)
    path('admin/', admin.site.urls),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

# Language-prefixed URLs: /uz/, /ru/, /en/
urlpatterns += i18n_patterns(
    path('', include('landing.urls')),        # Landing site
    path('users/', include('users.urls')),    # Users app
    prefix_default_language=False,            # /uz/ is served at / (no prefix for default)
)

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
