from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/django/", admin.site.urls),
    path("api/auth/", include("routes.auth_api")),
    path("api/admin/", include("routes.admin_api")),
    path("api/trainer/", include("routes.trainer_api")),
    path("api/student/", include("routes.student_api")),
]
