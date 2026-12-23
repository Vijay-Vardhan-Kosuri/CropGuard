from rest_framework import permissions, serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.rbac.permissions import HasRBACPermission

from .models import WeatherAlert, WeatherRecord
from .services import fetch_current_weather, generate_forecast, generate_weather_advisories


class WeatherRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherRecord
        fields = [
            "id",
            "location_name",
            "temperature_c",
            "humidity_pct",
            "rainfall_mm",
            "rainfall_probability_pct",
            "wind_speed_kmh",
            "condition",
            "provider",
            "is_live_api",
            "fetched_at",
        ]


class WeatherAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherAlert
        fields = [
            "id",
            "location_name",
            "alert_type",
            "severity",
            "crop_name",
            "title",
            "message",
            "created_at",
        ]


class CurrentWeatherView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "weather.view"

    def get(self, request):
        location = (
            request.query_params.get("location") or request.user.preferred_location or "Pune,IN"
        )
        lat = request.query_params.get("lat")
        lon = request.query_params.get("lon")
        crop_name = request.query_params.get("crop", "")
        growth_stage = request.query_params.get("growth_stage", "vegetative")

        weather = fetch_current_weather(
            location,
            lat=float(lat) if lat else None,
            lon=float(lon) if lon else None,
        )
        advisories = generate_weather_advisories(
            weather, crop_name=crop_name, growth_stage=growth_stage
        )
        return Response({"weather": weather, "advisories": advisories})


class WeatherForecastView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "weather.view"

    def get(self, request):
        location = (
            request.query_params.get("location") or request.user.preferred_location or "Pune,IN"
        )
        days = min(7, max(1, int(request.query_params.get("days", 5))))
        weather = fetch_current_weather(location)
        forecast = generate_forecast(weather, days=days)
        return Response(
            {
                "location_name": weather["location_name"],
                "is_stale": weather["is_stale"],
                "forecast": forecast,
            }
        )


class WeatherAlertsView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "weather.view"

    def get(self, request):
        location = (
            request.query_params.get("location") or request.user.preferred_location or "Pune,IN"
        )
        crop_name = request.query_params.get("crop", "")
        weather = fetch_current_weather(location)
        advisories = generate_weather_advisories(weather, crop_name=crop_name)
        stored = WeatherAlert.objects.filter(is_active=True)[:20]
        return Response(
            {
                "live_advisories": advisories,
                "stored_alerts": WeatherAlertSerializer(stored, many=True).data,
            }
        )


class WeatherHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "weather.view"

    def get(self, request):
        location = request.query_params.get("location", "")
        qs = WeatherRecord.objects.all()
        if location:
            qs = qs.filter(location_name__icontains=location)
        return Response(WeatherRecordSerializer(qs[:50], many=True).data)
