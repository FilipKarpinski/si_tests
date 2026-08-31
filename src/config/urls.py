from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from config.health import health_check

urlpatterns = [
    path("health/", health_check),
    path("admin/", admin.site.urls),
    path("", include("apps.assessments.urls")),
]


if settings.DEBUG:
    from debug_toolbar.toolbar import debug_toolbar_urls
    from django.conf.urls.static import static

    urlpatterns += debug_toolbar_urls()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
