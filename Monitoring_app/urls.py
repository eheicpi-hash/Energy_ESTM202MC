from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/latest/", views.api_latest, name="api_latest"),
    path("api/timeseries/", views.api_timeseries, name="api_timeseries"),
    path("api/ingest/", views.api_ingest, name="api_ingest"),  # ✅ AJOUT
]