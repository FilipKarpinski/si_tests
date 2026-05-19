from django.urls import path

from apps.assessments import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/age/", views.api_age, name="api_age"),
    path("api/normalize/", views.api_normalize, name="api_normalize"),
]
