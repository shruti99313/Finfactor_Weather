from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .provider import get_weather
from .cache_utils import TTL_LRU_Cache
import time

CACHE = TTL_LRU_Cache(max_entries=200)
TTL = 300  # 5 minutes

def make_key(city, units):
    return f"{city.lower()}|{units}"

@api_view(['GET'])
def health(request):
    return Response({"status": "ok"})

@api_view(['GET'])
def weather(request):
    city = request.GET.get("city")
    units = request.GET.get("units", "metric")

    if not city:
        return Response({"error": "city is required"}, status=400)

    key = make_key(city, units)
    cached = CACHE.get(key)

    if cached:
        raw, cached_at, ttl = cached
        raw["provider"] = {
            "cached": True,
            "cached_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(cached_at)),
            "expires_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(cached_at + ttl))
        }
        return Response(raw)

    result = get_weather(city, units)
    if result is None:
        return Response({"error": "city not found"}, status=404)

    CACHE.put(key, result, TTL)

    result["provider"] = {
        "cached": False,
        "cached_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time())),
        "expires_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + TTL))
    }
    return Response(result)

def home(request):
    return render(request, "index.html")
