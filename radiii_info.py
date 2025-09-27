from open_weather import get_weather_info
import os
import logging
import json
import asyncio
from dotenv import load_dotenv
from urllib.parse import quote 
import httpx


CONCURRENCY_LIMIT = 5
semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

load_dotenv()
api_key = os.getenv("GEOCODING_APIONE_KEY")
if not api_key:
    raise Exception("Error: api_key is not available")

headers = {"Accept": "application/json"}


#logging
def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('geo_analysis.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)
logger = setup_logging()

json_data_source = "GeoFraming_data_cleaned_output.json"
#Default coordinates to Nairobi always

async def get_radii_info(lat: float=1.2921, lon: float=36.8219):
    data = extract_data_source_file()
    flattened_output = process_extracted_data(data)
    return flattened_output
    
def extract_data_source_file(data_source=json_data_source):
    if not os.path.exists(data_source):
        logger.info(f"Error: The file '{data_source}' does not exist.")
        return []
    try:
        with open(data_source, "r", encoding='utf-8', errors='ignore') as infile:
            content = infile.read()
            # Fix split between objects (replace '}\n{' with '},{')
            fixed_content = "[" + content.replace("}\n{", "},{") + "]"
            data = json.loads(fixed_content)
            return data
    except IOError as e:
        logger.error(f"Error: Could not open or read file '{data_source}': {e}")
        return []
    except Exception as e:
        logger.erro(f"An unexpected error occurred with file '{data_source}': {e}")
        return []

def process_extracted_data(extracted_data_list):
    """
    Processes a list of extracted data dictionaries into a flat list of location dictionaries.

    Args:
        extracted_data_list (list): A list of dictionaries, where each dictionary
                                    can contain 'coordinates' or 'locations'.

    Returns:
        list: A list of flattened dictionaries, each representing a single location,
              or an error message if the input is not a list.
    """
    if not isinstance(extracted_data_list, list):
        return {"error": "Input data must be a list."}

    flattened_locations = []

    # Keep track of the last seen coordinates for items that don't explicitly have them
    current_coordinates = None

    for entry in extracted_data_list:
        if 'coordinates' in entry and entry['coordinates']:
            current_coordinates = entry['coordinates']
        
        if 'locations' in entry and isinstance(entry['locations'], list):
            for location_item in entry['locations']:
                flattened_location = {}

                # Inherit coordinates from the last seen 'coordinates' if not present in location_item
                # Or extract from location_coordinates if it's a POINT string
                if 'location_coordinates' in location_item:
                    point_str = location_item['location_coordinates']
                    if point_str.startswith('POINT ('):
                        coords_str = point_str.replace('POINT (', '').replace(')', '').strip()
                        parts = coords_str.split(' ')
                        if len(parts) == 2:
                            try:
                                # Note: OSM typically uses longitude first in POINT(lon lat)
                                # but your data parsing was lat then lon for the parent.
                                # Let's assume POINT (lon lat) for consistency with common standards.
                                flattened_location['longitude'] = float(parts[0])
                                flattened_location['latitude'] = float(parts[1])
                            except ValueError:
                                flattened_location['location_coordinates_raw'] = point_str # Keep raw if parsing fails
                        else:
                             flattened_location['location_coordinates_raw'] = point_str # Keep raw if format is unexpected
                    else:
                        flattened_location['location_coordinates_raw'] = point_str # Keep raw if not POINT format
                
                # Use parent coordinates if specific location coordinates aren't easily parsed
                if current_coordinates and 'latitude' not in flattened_location:
                    try:
                        lat_lon_parts = current_coordinates.split(':+:')
                        if len(lat_lon_parts) == 2:
                            # Assuming parent coordinates are lat:+:lon
                            flattened_location['parent_latitude'] = float(lat_lon_parts[0])
                            flattened_location['parent_longitude'] = float(lat_lon_parts[1])
                    except ValueError:
                        flattened_location['parent_coordinates_raw'] = current_coordinates


                if 'element_id' in location_item:
                    flattened_location['element_id'] = str(location_item['element_id'])

                if 'location_name' in location_item:
                    # Clean up 'NaN' and excessive spacing
                    name = str(location_item['location_name']).replace('NaN', '').strip()
                    name = ' '.join(name.split()) # Remove extra internal spaces
                    if name: # Only add if it's not empty after cleaning
                        flattened_location['location_name'] = name
                
                # Flatten location_category
                if 'location_category' in location_item:
                    category = location_item['location_category']
                    if isinstance(category, dict):
                        # Join key-value pairs from the dictionary
                        category_parts = [f"{k}:{v}" for k, v in category.items()]
                        flattened_location['location_category'] = ", ".join(category_parts)
                    elif isinstance(category, str):
                        flattened_location['location_category'] = category
                    # If it's something else, we ignore it or add a specific handler

                if 'category_type' in location_item:
                    flattened_location['category_type'] = str(location_item['category_type'])

                # *** NEW ADDITION: sub_category ***
                if 'sub_category' in location_item:
                    flattened_location['sub_category'] = str(location_item['sub_category'])
                
                # Only add if we found at least one key other than 'coordinates' (from empty lists)
                if len(flattened_location) > 0:
                    flattened_locations.append(flattened_location)

    return flattened_locations

async def get_geocoding(city_name: str):
    url = (
        f"https://api.geoapify.com/v1/geocode/search?"
        f"text={quote(city_name)}&apiKey={api_key}"
    )
    async with semaphore:
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url, headers=headers, timeout=10.0)
                resp.raise_for_status()
                data = resp.json()
                features = data.get("features", [])
                if not features:
                    logging.error("No geocoding results for: %s", city_name)
                    return None
                coords = features[0]["geometry"]["coordinates"]  # [lon, lat]
                lon, lat = coords[0], coords[1]
                return lat, lon
            except Exception as e:
                logging.error("Error in get_geocoding for %s: %s", city_name, e)
                return None


# async def main():
#     lat: float=1.2921
#     lon: float=36.8219
#     weather_information = await get_weather_info(lat, lon)
#     logger.info("======== WEATHER INFORMATION ==================")
#     logger.info(json.dumps(weather_information, indent=4))
#     radii_places = await get_radii_info(lat, lon)
#     logger.info("======== GEOCODING DATA ==================")
#     logger.info(json.dumps(radii_places, indent=4)) 

#asyncio.run(main())