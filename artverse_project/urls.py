from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from academy import views as academy_views

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("api/", include("academy.urls")),
    path("plates/<str:plate_key>.svg", academy_views.serve_svg_plate, name="svg_plate"),
]

# Serve uploaded media files in local development
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# SPA catch-all route (serves templates/index.html for all 22 client routes)
urlpatterns += [
    re_path(r"^(?!api/|media/|static/|plates/|django-admin/).*$", academy_views.spa_entry, name="spa_entry"),
]
