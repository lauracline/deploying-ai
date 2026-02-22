"""
Weatherstack Service Module 

This module provides a simple service layer for retrieving current weather data from the WeatherStack API and 
transforming it into natural language text. 

IMPORTANT:
- The API Key is stored in a .secrets file 

"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests

#-----------------
# Configuration --
#-----------------

WEATHERSTACK_BASE_URL = 'http://api.weatherstack.com'

#--------------------
# Custom Exception --
#--------------------

class WeatherstackError(Exception):
    """
    Custom exception for Weatherstack-related failuress. 
    Raised when:
    - API key is missing 
    - Network errors occur
    - Weatherstack returns an error payload
    """
    pass

#--------------
# Data Model --
#--------------

@dataclass
class WeatherSummary:
    """
    Structured representation of important weather data.

    This allows us to separate:
    - 1. Raw API data
    - 2. Clean Python object
    - 3. Human user-friendly formatted output
    """
    location_name: str
    region: str
    country: str
    localtime: str
    description: str
    temperature_c: Optional[int]
    feelslike_c: Optional[int]
    humidity_pct: Optional[int]
    wind_kph: Optional[int]

    def to_friendly_text(self) -> str:
        """
        Convert structured weather data into natural language text.

        Important:
        - We DO NOT return raw JSON from API
        - We tranform the structured data into user friendly readable output 

        """
        lines = [
            f"Here is the current weather for {self.location_name},"
            f"{self.region} ({self.country}) as of {self.localtime}:",
            f"- Conditions: {self.description}", 
        ]

        if self.temperature_c is not None:
            temp_line = f"- Temperature: {self.temperature_c} Degrees Celsius, "
            if self.feelslike_c is not None:
                temp_line += f"feels like {self.feelslike_c} Degrees Celsius"
            lines.append(temp_line)

        if self.humidity_pct is not None:
            lines.append(f"- Humidity: {self.humidity_pct}%")

        if self.wind_kph is not None:
            lines.append(f" -Wind speed: {self.wind_kph} km/h")

        return "\n".join(lines) 
    
#--------------------------
# Internal Parsing Logic --
#--------------------------

def _parse_weatherstack_payload(data: Dict[str, Any]) -> WeatherSummary:
    """
    Convert raw JSON response from Weatherstack into WeatherSummary.
    
    Raises WeatherStackError if the API returned an error. 
    """

    # Weatherstack includes errors inside the JSON body
    if "error" in data:
        error_info = data["error"]
        code = error_info.get("code")
        message = error_info.get("info", "Unknown error.")
        raise WeatherstackError(f"Weatherstack error {code}: {message}")
    
    location = data.get("location", {})
    current = data.get("current", {})

    # Extract description safely 
    descriptions = current.get("weather_descriptions", [])
    description = descriptions[0] if descriptions else "Unknown conditions"

    # Helper function to safely convert values to integers
    def safe_int(value: Any) -> Optional[int]:
        try:
            return int(value) if value is not None else None
        except (ValueError, TypeError):
            return None
        
    return WeatherSummary(
        location_name= str(location.get("name", "Unknown location")),
        region = str(location.get("region", "")),
        country = str(location.get("country", "")),
        localtime = str(location.get("localtime", "Unknown time")),
        description = str(description),
        temperature_c = safe_int(current.get("temperature")),
        feelslike_c = safe_int(current.get("feelslike")),
        humidity_pct = safe_int(current.get("humidity")),
        wind_kph = safe_int(current.get("wind_speed")),
    )

#---------------------------
# Public Service Function --
#---------------------------

def get_current_weather_summary(query: str) -> WeatherSummary:
    """
    Fetch current weather for a given location
    
    :param query: query(str): City name, zip code, or coordinates
    :type query: str
    :return: WeatherSummary object
    :rtype: WeatherSummary
    """

    #Retrieve API key from environment 

    api_key = os.getenv("WEATHERSTACK_API_KEY")

    if not api_key:
        raise WeatherstackError(
            "WEATHERSTACK_API_KEY not found. "
            "Ensure .secrets is loaded using dotenv"
        )
    
    url = f"{WEATHERSTACK_BASE_URL}/current"

    params = {
        "access_key": api_key,
        "query": query,
        "units": "m", # Celsius
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
    except requests.RequestException as e:
        raise WeatherstackError(f"Network error: {e}") from e
    except ValueError:
        raise WeatherstackError("Invalid JSON response from Weatherstack.")
    
    return _parse_weatherstack_payload(data)

def get_current_weather_friendly_text(query: str) -> str:
    """
    Function that returns transformed, human-readable weather text. 
    """
    summary = get_current_weather_summary(query)
    return summary.to_friendly_text()