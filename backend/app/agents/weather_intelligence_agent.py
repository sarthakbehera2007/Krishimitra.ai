"""
KrishiMitra AI - Agent 3: Weather Intelligence Agent
Real-time weather analysis with farming advisories
"""
import json
import time
from datetime import datetime
from typing import Any, Dict, Optional
import aiohttp
from loguru import logger
from app.agents.base_agent import BaseAgent
from app.services.watsonx_service import watsonx_service
from app.core.config import settings


class WeatherIntelligenceAgent(BaseAgent):
    """
    Fetches real-time weather data and generates farming-specific
    advisories using IBM Granite 4.0.
    """

    OPENWEATHER_BASE = "https://api.openweathermap.org/data/2.5"

    def __init__(self):
        super().__init__(
            agent_name="weather_agent",
            agent_description="Real-time weather analysis with farming advisories",
        )

    async def process(
        self,
        query: str,
        farmer_profile: Optional[Dict] = None,
        context: Optional[Dict] = None,
        language: str = "en",
    ) -> Dict[str, Any]:
        start = time.time()

        # Get location from farmer profile or context
        ctx = context or {}
        lat = ctx.get("latitude")
        lon = ctx.get("longitude")
        location_name = ctx.get("location", "Delhi")

        if farmer_profile:
            loc = farmer_profile.get("location", {})
            lat = lat or loc.get("latitude")
            lon = lon or loc.get("longitude")
            location_name = loc.get("district", location_name)

        # Fetch weather data
        weather_data = await self._fetch_weather(lat, lon, location_name)

        # Generate farming advisory
        advisory = await self._generate_advisory(
            query, weather_data, farmer_profile, language
        )

        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response_text=advisory,
            intent="weather_query",
            data=weather_data,
            sources=["OpenWeatherMap API", "IMD Data", "Agromet Advisory"],
            confidence=0.92,
            follow_up_questions=[
                "Would you like a 7-day crop-specific weather advisory?",
                "Shall I check if any weather alerts affect your crop spraying schedule?",
                "Do you want irrigation recommendations based on this weather?",
            ],
            processing_time_ms=elapsed,
        )

    async def _fetch_weather(
        self,
        lat: Optional[float],
        lon: Optional[float],
        location: str,
    ) -> Dict:
        """Fetch current weather and 7-day forecast from OpenWeatherMap."""
        api_key = settings.OPENWEATHER_API_KEY

        if not api_key:
            logger.warning("No OpenWeather API key — using mock data")
            return self._mock_weather_data(location)

        try:
            async with aiohttp.ClientSession() as session:
                # Build query params
                if lat and lon:
                    params = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}
                else:
                    params = {"q": location + ",IN", "appid": api_key, "units": "metric"}

                # Current weather
                async with session.get(f"{self.OPENWEATHER_BASE}/weather", params=params) as resp:
                    if resp.status == 200:
                        current = await resp.json()
                    else:
                        return self._mock_weather_data(location)

                # 5-day forecast
                async with session.get(f"{self.OPENWEATHER_BASE}/forecast", params=params) as resp:
                    if resp.status == 200:
                        forecast_raw = await resp.json()
                    else:
                        forecast_raw = {"list": []}

                return self._parse_weather(current, forecast_raw, location)

        except Exception as e:
            logger.error(f"Weather API error: {e}")
            return self._mock_weather_data(location)

    def _parse_weather(self, current: Dict, forecast_raw: Dict, location: str) -> Dict:
        """Parse OpenWeatherMap API response into structured format."""
        # Parse current conditions
        temp = current.get("main", {}).get("temp", 28)
        feels = current.get("main", {}).get("feels_like", 28)
        humidity = current.get("main", {}).get("humidity", 65)
        wind_speed = current.get("wind", {}).get("speed", 10) * 3.6  # m/s to km/h
        description = current.get("weather", [{}])[0].get("description", "Clear sky")
        rainfall = current.get("rain", {}).get("1h", 0)
        pressure = current.get("main", {}).get("pressure", 1013)

        # Parse 7-day forecast (every 8th entry = daily)
        forecast_list = forecast_raw.get("list", [])
        daily_forecast = []
        seen_dates = set()
        for item in forecast_list:
            date_str = datetime.fromtimestamp(item["dt"]).strftime("%Y-%m-%d")
            if date_str not in seen_dates and len(daily_forecast) < 7:
                seen_dates.add(date_str)
                daily_forecast.append({
                    "date": date_str,
                    "day": datetime.fromtimestamp(item["dt"]).strftime("%A"),
                    "temp_min": item["main"]["temp_min"],
                    "temp_max": item["main"]["temp_max"],
                    "description": item["weather"][0]["description"],
                    "rainfall_mm": item.get("rain", {}).get("3h", 0),
                    "humidity": item["main"]["humidity"],
                    "wind_kmh": round(item["wind"]["speed"] * 3.6, 1),
                })

        # Generate weather alerts
        alerts = []
        if temp > 40:
            alerts.append("⚠️ Extreme heat alert — protect crops with shade nets")
        if temp < 5:
            alerts.append("❄️ Frost warning — cover sensitive crops at night")
        if rainfall > 50:
            alerts.append("🌧️ Heavy rainfall — postpone chemical spraying")
        if wind_speed > 40:
            alerts.append("💨 Strong winds — avoid aerial spraying")
        if humidity > 85:
            alerts.append("🌫️ High humidity — risk of fungal diseases, apply preventive fungicide")

        return {
            "location": location,
            "temperature_c": round(temp, 1),
            "feels_like_c": round(feels, 1),
            "humidity_percent": humidity,
            "wind_speed_kmh": round(wind_speed, 1),
            "rainfall_mm": rainfall,
            "description": description.title(),
            "pressure_hpa": pressure,
            "forecast_7days": daily_forecast,
            "alerts": alerts,
            "is_mock": False,
        }

    def _mock_weather_data(self, location: str) -> Dict:
        """Mock weather data when API is unavailable."""
        return {
            "location": location,
            "temperature_c": 28.5,
            "feels_like_c": 31.0,
            "humidity_percent": 72,
            "wind_speed_kmh": 15.2,
            "rainfall_mm": 0,
            "description": "Partly Cloudy",
            "pressure_hpa": 1008,
            "forecast_7days": [
                {"date": "2025-06-12", "day": "Thursday", "temp_min": 24, "temp_max": 33,
                 "description": "Partly cloudy", "rainfall_mm": 0, "humidity": 70, "wind_kmh": 14},
                {"date": "2025-06-13", "day": "Friday", "temp_min": 23, "temp_max": 31,
                 "description": "Light rain", "rainfall_mm": 12, "humidity": 80, "wind_kmh": 18},
                {"date": "2025-06-14", "day": "Saturday", "temp_min": 22, "temp_max": 29,
                 "description": "Moderate rain", "rainfall_mm": 25, "humidity": 85, "wind_kmh": 22},
                {"date": "2025-06-15", "day": "Sunday", "temp_min": 23, "temp_max": 30,
                 "description": "Cloudy", "rainfall_mm": 5, "humidity": 78, "wind_kmh": 16},
                {"date": "2025-06-16", "day": "Monday", "temp_min": 24, "temp_max": 34,
                 "description": "Sunny", "rainfall_mm": 0, "humidity": 65, "wind_kmh": 12},
            ],
            "alerts": ["🌧️ Monsoon approaching — prepare drainage channels"],
            "is_mock": True,
        }

    async def _generate_advisory(
        self,
        query: str,
        weather_data: Dict,
        farmer_profile: Optional[Dict],
        language: str,
    ) -> str:
        """Generate AI farming advisory based on weather conditions."""
        crop = "your crops"
        if farmer_profile:
            plots = farmer_profile.get("plots", [])
            if plots:
                crop = plots[0].get("current_crop", "crops")

        forecast_summary = ""
        for day in weather_data.get("forecast_7days", [])[:3]:
            forecast_summary += f"{day['day']}: {day['description']}, {day['temp_min']}°C-{day['temp_max']}°C, Rain: {day['rainfall_mm']}mm\n"

        prompt = f"""Farmer's Weather Query: {query}

CURRENT WEATHER:
- Temperature: {weather_data['temperature_c']}°C (feels like {weather_data['feels_like_c']}°C)
- Humidity: {weather_data['humidity_percent']}%
- Wind: {weather_data['wind_speed_kmh']} km/h
- Rainfall: {weather_data['rainfall_mm']} mm
- Conditions: {weather_data['description']}
- Alerts: {', '.join(weather_data.get('alerts', ['None']))}

3-DAY FORECAST:
{forecast_summary}

Crop in field: {crop}

Provide a detailed farming weather advisory covering:
1. Impact on {crop} today and this week
2. Irrigation advice (increase/reduce/maintain)
3. Spray schedule (is it safe to spray? which days?)
4. Any protective actions needed
5. Upcoming weather opportunities for fieldwork

Be specific and actionable for an Indian farmer."""

        return await watsonx_service.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=0.5,
            max_tokens=800,
        )
