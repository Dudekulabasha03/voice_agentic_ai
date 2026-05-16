"""
Weather Skill — Updated to use wttr.in (No API Key Required)
"""

import json
import requests
from typing import List, Dict, Any, Callable
from core.skill import Skill


class WeatherSkill(Skill):
    """Skill for getting weather information without requiring an API key."""

    @property
    def name(self) -> str:
        return "weather_skill"

    def get_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get current weather for a city.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "location": {
                                "type": "string",
                                "description": "City name (default: automatically detected from IP)"
                            }
                        }
                    }
                }
            }
        ]

    def get_functions(self) -> Dict[str, Callable]:
        return {
            "get_weather": self.get_weather,
            # Maintain compatibility with old engine calls if any
            "get_current_location_weather": self.get_weather 
        }

    def get_weather(self, location=""):
        """Get weather using wttr.in."""
        try:
            # wttr.in returns text or JSON
            url = f"https://wttr.in/{location}?format=j1"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            current = data['current_condition'][0]
            temp = current['temp_C']
            desc = current['weatherDesc'][0]['value']
            city = data['nearest_area'][0]['region'][0]['value']
            
            result = f"The current weather in {location or city} is {desc} with a temperature of {temp}°C."
            return json.dumps({"status": "success", "message": result})
        except Exception as e:
            # Fallback to simple format if JSON fails
            try:
                url = f"https://wttr.in/{location}?format=%C+%t"
                res = requests.get(url, timeout=10).text
                return json.dumps({"status": "success", "message": f"The weather is {res}."})
            except:
                return json.dumps({"status": "error", "message": f"Could not retrieve weather: {e}"})
