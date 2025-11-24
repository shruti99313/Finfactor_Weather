from django.urls import path
from .views import health, weather,home

urlpatterns = [
    path("health/", health, name="health"),
    path("weather/", weather, name="weather"),
     path("", home, name="home"),
]
