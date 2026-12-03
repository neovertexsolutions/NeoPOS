from django.urls import path

from . import views

app_name = "business"

urlpatterns = [
    path("settings/business/", views.business_setup, name="setup"),
]
