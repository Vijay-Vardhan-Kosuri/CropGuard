from django.urls import path

from .views import CurrentWeatherView, WeatherAlertsView, WeatherForecastView, WeatherHistoryView

urlpatterns = [
    path("weather/current/", CurrentWeatherView.as_view(), name="weather-current"),
    path("weather/forecast/", WeatherForecastView.as_view(), name="weather-forecast"),
    path("weather/alerts/", WeatherAlertsView.as_view(), name="weather-alerts"),
    path("weather/history/", WeatherHistoryView.as_view(), name="weather-history"),
]
