import requests
from datetime import datetime
from shared.config import resolve_location


def get_weather_forecast(location: str, days: int = 7) -> dict:
    """Fetch a weather forecast from Open-Meteo for the given location.

    Args:
        location: City name — 'columbus' or 'cincinnati'. Defaults to Columbus.
        days: Number of forecast days to retrieve (1–16). Defaults to 7.

    Returns:
        A dict with daily forecasts including high/low temps, precipitation
        probability, and a weather description for each day.
    """
    loc = resolve_location(location)
    days = max(1, min(days, 16))

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": loc["lat"],
        "longitude": loc["lon"],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max",
            "weathercode",
            "windspeed_10m_max",
        ],
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
        "timezone": loc["timezone"],
        "forecast_days": days,
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch weather for {loc['city_name']}: {e}"}

    daily = data.get("daily", {})
    dates = daily.get("time", [])
    highs = daily.get("temperature_2m_max", [])
    lows = daily.get("temperature_2m_min", [])
    precip_prob = daily.get("precipitation_probability_max", [])
    weather_codes = daily.get("weathercode", [])
    wind_speeds = daily.get("windspeed_10m_max", [])

    forecasts = []
    for i, date_str in enumerate(dates):
        code = weather_codes[i] if i < len(weather_codes) else 0
        forecasts.append({
            "date": date_str,
            "day_of_week": datetime.strptime(date_str, "%Y-%m-%d").strftime("%A"),
            "high_f": highs[i] if i < len(highs) else None,
            "low_f": lows[i] if i < len(lows) else None,
            "precipitation_probability_pct": precip_prob[i] if i < len(precip_prob) else None,
            "wind_speed_mph": wind_speeds[i] if i < len(wind_speeds) else None,
            "conditions": _weather_code_to_description(code),
        })

    return {
        "location": loc["city_name"],
        "forecasts": forecasts,
    }


def _weather_code_to_description(code: int) -> str:
    """Convert WMO weather interpretation code to a human-readable description."""
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Foggy", 48: "Icy fog",
        51: "Light drizzle", 53: "Moderate drizzle", 55: "Heavy drizzle",
        61: "Light rain", 63: "Moderate rain", 65: "Heavy rain",
        71: "Light snow", 73: "Moderate snow", 75: "Heavy snow",
        77: "Snow grains",
        80: "Light showers", 81: "Moderate showers", 82: "Heavy showers",
        85: "Light snow showers", 86: "Heavy snow showers",
        95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail",
    }
    return descriptions.get(code, f"Weather code {code}")
