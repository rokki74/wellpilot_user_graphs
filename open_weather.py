import httpx
from dotenv import load_dotenv
import os
import json
load_dotenv()

API_KEY = os.getenv("OPEN_WEATHER_API_KEY")
if not API_KEY:
    raise ValueError("API key for OpenWeather is not set. Please check your .env file.")


async def get_weather_info(latitude, longitude):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={latitude}&lon={longitude}&appid={API_KEY}"
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url)
            response.raise_for_status() # Raises an exception for 4xx/5xx responses

            data = response.json()
            flattened_weather_json = process_weather_data(data)
            print(json.dumps(flattened_weather_json, indent=4))
            return flattened_weather_json
            
        except httpx.RequestError as exc:
            print(f"An error occurred while requesting {exc.request.url!r}: {exc}")
            return {"error": f"Network or request error: {exc}"}
        except httpx.HTTPStatusError as exc:
            print(f"Error response {exc.response.status_code} while requesting {exc.request.url!r}: {exc.response.text}")
            return {"error": f"HTTP status error: {exc.response.status_code}"}
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return {"error": f"An unexpected error occurred: {e}"}


def process_weather_data(data):
    """
    Processes raw OpenWeatherMap data to extract specific information
    into a flat JSON-like dictionary.

    Args:
        data (dict): The raw weather data dictionary from OpenWeatherMap.

    Returns:
        dict: A flat dictionary containing selected weather information,
              or an error dictionary if essential data is missing.
    """
    if not data:
        return {"error": "No data provided"}

    # Initialize a dictionary to store our flattened output
    output_data = {}

    # Temperature and Feels Like
    if 'main' in data:
        if 'temp' in data['main']:
            output_data['temperature_celsius'] = round(data['main']['temp'] - 273.15, 2)
        if 'feels_like' in data['main']:
            output_data['feels_like_celsius'] = round(data['main']['feels_like'] - 273.15, 2)
        if 'humidity' in data['main']:
            output_data['humidity'] = data['main']['humidity']
        if 'pressure' in data['main']:
            output_data['pressure'] = data['main']['pressure']
        if 'sea_level' in data['main']:
            output_data['sea_level'] = data['main']['sea_level']
        if 'grnd_level' in data['main']:
            output_data['ground_level'] = data['main']['grnd_level']
    else:
        # Handle cases where 'main' key might be missing
        return {"error": "Essential 'main' weather data missing."}

    # Visibility
    if 'visibility' in data:
        output_data['visibility'] = data['visibility']

    # Wind Speed
    if 'wind' in data and 'speed' in data['wind']:
        output_data['wind_speed'] = data['wind']['speed']

    # Cloud Description
    if 'clouds' in data and 'all' in data['clouds']:
        cloud_percentage = data['clouds']['all']
        if cloud_percentage < 10:
            output_data['cloud_description'] = "clear sky"
        elif 10 <= cloud_percentage < 30:
            output_data['cloud_description'] = "few clouds"
        elif 30 <= cloud_percentage < 60:
            output_data['cloud_description'] = "scattered clouds"
        elif 60 <= cloud_percentage < 90:
            output_data['cloud_description'] = "broken clouds"
        else:
            output_data['cloud_description'] = "overcast clouds"
    elif 'weather' in data and data['weather']:
        # Fallback to general weather description if 'clouds.all' is not perfect
        output_data['cloud_description'] = data['weather'][0].get('description', 'N/A')
    else:
        output_data['cloud_description'] = "N/A" # Default if no cloud info is found

    # Name and Timezone
    if 'name' in data:
        output_data['coordinates'] = data['coord']
    if 'name' in data:
        output_data['name'] = data['name']
    if 'timezone' in data:
        output_data['timezone'] = data['timezone']

    return output_data