"""
✏️ DEVELOPER CODE - IMPLEMENT YOUR BUSINESS LOGIC HERE

This file contains the business logic for your Lambda function.
You should implement the process_request() method with your custom logic.

The handler.py file is infrastructure code and should NOT be modified.
"""

import json
import logging
from typing import Dict, Any, Optional
from chask_foundation.backend.models import OrchestrationEvent
import requests
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class FunctionBackend:
    """
    Backend class containing business logic for DemoPompeyo2Fn.

    This class contains ONLY business logic - no infrastructure concerns.

    Developers implement the process_request() method to:
    - Extract parameters using helper methods
    - Perform business logic
    - Return result strings

    The handler (infrastructure code) automatically:
    - Sends responses to the orchestrator
    - Preserves test flags
    - Handles errors and exceptions
    - Frees the agent
    """

    def __init__(self, orchestration_event: OrchestrationEvent):
        """
        Initialize backend with orchestration event.

        Args:
            orchestration_event: The orchestration event containing all request data
        """
        self.orchestration_event = orchestration_event
        logger.info(f"Initialized FunctionBackend for org: {orchestration_event.organization.organization_id}")

    def process_request(self) -> str:
        """
        Get 7-day weather forecast for a given city using Open-Meteo API.

        Returns:
            String result with weather forecast to display to the user

        Raises:
            Exception: Any exception will be caught by handler and sent as error response
        """
        # Extract parameters from tool call
        tool_args = self._extract_tool_args()

        # Get required parameters
        city = tool_args.get("city")
        if not city:
            error_msg = "Missing required parameter: city"
            logger.error(error_msg)
            raise ValueError(error_msg)

        logger.info(f"Fetching weather forecast for city: {city}")

        # Get coordinates for the city
        coordinates = self._geocode_city(city)

        # Get weather forecast
        forecast = self._get_weather_forecast(coordinates["lat"], coordinates["lon"], city)

        logger.info(f"Successfully retrieved weather forecast for {city}")
        return forecast

    def _geocode_city(self, city: str) -> Dict[str, Any]:
        """
        Convert city name to coordinates using Open-Meteo Geocoding API.

        Args:
            city: City name

        Returns:
            Dictionary with lat, lon, and display_name

        Raises:
            ValueError: If city not found
        """
        geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        }

        try:
            response = requests.get(geocoding_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if not data.get("results"):
                raise ValueError(f"City '{city}' not found. Please check the spelling and try again.")

            result = data["results"][0]
            return {
                "lat": result["latitude"],
                "lon": result["longitude"],
                "display_name": f"{result['name']}, {result.get('country', '')}"
            }

        except requests.exceptions.RequestException as e:
            logger.error(f"Geocoding API request failed: {e}")
            raise ValueError(f"Failed to find coordinates for city '{city}': {str(e)}")

    def _get_weather_forecast(self, lat: float, lon: float, city: str) -> str:
        """
        Get 7-day weather forecast using Open-Meteo API.

        Args:
            lat: Latitude
            lon: Longitude
            city: City name for display

        Returns:
            Formatted weather forecast string

        Raises:
            ValueError: If API request fails
        """
        weather_url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
            "timezone": "auto",
            "forecast_days": 7
        }

        try:
            response = requests.get(weather_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Format the forecast
            return self._format_forecast(data, city)

        except requests.exceptions.RequestException as e:
            logger.error(f"Weather API request failed: {e}")
            raise ValueError(f"Failed to fetch weather forecast: {str(e)}")

    def _format_forecast(self, data: Dict[str, Any], city: str) -> str:
        """
        Format weather data into a readable string.

        Args:
            data: Weather API response data
            city: City name

        Returns:
            Formatted forecast string
        """
        daily = data.get("daily", {})
        dates = daily.get("time", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        precipitation = daily.get("precipitation_sum", [])
        weather_codes = daily.get("weathercode", [])

        # Weather code descriptions (WMO Weather interpretation codes)
        weather_descriptions = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow",
            73: "Moderate snow",
            75: "Heavy snow",
            77: "Snow grains",
            80: "Slight rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            85: "Slight snow showers",
            86: "Heavy snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm with slight hail",
            99: "Thunderstorm with heavy hail"
        }

        result = f"📍 **7-Day Weather Forecast for {city}**\n\n"

        for i in range(len(dates)):
            date_str = dates[i]
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            day_name = date_obj.strftime("%A, %B %d")

            weather_code = weather_codes[i] if i < len(weather_codes) else 0
            weather_desc = weather_descriptions.get(weather_code, "Unknown")

            temp_high = temp_max[i] if i < len(temp_max) else "N/A"
            temp_low = temp_min[i] if i < len(temp_min) else "N/A"
            precip = precipitation[i] if i < len(precipitation) else 0

            result += f"**{day_name}**\n"
            result += f"  🌡️  High: {temp_high}°C | Low: {temp_low}°C\n"
            result += f"  ☁️  {weather_desc}\n"
            result += f"  💧 Precipitation: {precip} mm\n\n"

        result += f"\n_Data provided by Open-Meteo.com_"

        return result

    def _extract_tool_args(self) -> Dict[str, Any]:
        """
        Extract tool call arguments from orchestration event.

        Returns:
            Dictionary of tool call arguments
        """
        extra_params = self.orchestration_event.extra_params or {}
        tool_calls = extra_params.get("tool_calls", [])

        if not tool_calls:
            logger.warning("No tool calls found in orchestration event")
            return {}

        # Get first tool call and return its arguments
        tool_call = tool_calls[0]
        return tool_call.get("args", {})

    def _extract_widget_params(self, param_names: list) -> Dict[str, Any]:
        """
        Extract widget parameters supporting both production and test formats.

        This helper handles two widget data formats:
        - Production: {"widgets": [{"name": "param", "value": "val"}]}
        - Test: {"param": "val"}

        Args:
            param_names: List of parameter names to extract

        Returns:
            Dictionary with extracted parameter values

        Example:
            params = self._extract_widget_params(["api_token", "api_url"])
            api_token = params["api_token"]
        """
        widget_data = self.orchestration_event.extra_params.get("widget_data", {})

        # Try nested widgets array first (production format)
        widgets = widget_data.get("widgets", [])
        widget_values = {w.get("name"): w.get("value") for w in widgets}

        # Extract params with fallback to direct access (test format)
        result = {}
        for param_name in param_names:
            result[param_name] = widget_values.get(param_name) or widget_data.get(param_name)

        return result
