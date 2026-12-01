""" Retrieve GPS coordinates for findspots via OpenStreetMap.

This module returns GPS coordinates for a given findspot.
Coordinates are retrieved from OpenStreetMap and saved in a local cache file to minimize API requests.


References:
    This script is based on the implementation from https://github.com/Mcsim13/Coin-Die-SNA
    Licensed under CC BY-NC-SA 4.0
    Modifications: 
                - `init_cache`: Cache initialization via function
                - `get_findspot_geojson`: Change 'User-Agent' for OpenStreetMap request, Pause after the request to avoid 'Too Many Requests' error (429)
    Modifications by Anna-Lena Buccoli (2026)

"""

import os
import json
import requests
import re
import time

cache = {}
CACHE_FILE = "cache/location_cache_geojson.json"

def init_cache():
    """ Initialization of cache from cache file """

    cache_dir = os.path.dirname(os.path.abspath(CACHE_FILE)) # Extract the directory path "cache"

    # 1. Check and create the directory if it does not exist
    if not os.path.exists(cache_dir):
        # Create the directory recursively (including parent directories if necessary)
        os.makedirs(cache_dir)
        print(f"Created cache directory: {cache_dir}")

    # 2. Handle file reading/initialization
    if os.path.exists(CACHE_FILE):
        # If the file exists, load the cache
        with open(CACHE_FILE, "r") as f:
            # Use a try/except block to catch potential JSON decoding errors (e.g., if the file is empty)
            try:
                global cache
                cache = json.load(f)
                print("cache loaded successfully.")
            except json.JSONDecodeError:
                print("Error decoding JSON from cache file. Starting with an empty cache.")


def get_findspot_geojson(findspot):
    """ Get GeoJSON entry for findspot from cache or request on openstreetmap

        Args:
            findspot (str): Name of a findspot

        Returns:
            dict | None: GeoJSON entry as dictionary, or None if no coordinates could be found
    """

    if findspot in cache:
        return cache[findspot]

    search_fs = findspot.replace("District", "")

    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": search_fs,
        "format": "geojson"
    }
    headers = {
        "User-Agent": "coin-die-multisimnet/0.1"
    }
    response = requests.get(url, params=params, headers=headers)
    time.sleep(1.5) # Avoid 'Too Many Requests' error (429)

    if response.status_code == 200:     
        res_data = response.json()
        cache[findspot] = res_data

        with open(CACHE_FILE, "w") as file:
            json.dump(cache, file)

        print(f"Fetched: Findspot {findspot}")
        return res_data
    else:
        print(f"Error: Findspot {findspot}: {response.status_code} {response.text}")
        return None


def get_findspot_coordinate(findspot):
    """ Get GPS coordinates for a findspot

        Args:
            findspot (str): Name of the findspot
        
        Returns:
            tuple[float, float]: GPS coordinates as a tuple, or (0.0, 0.0) if no coordinates were found
    """

    try:
        geojson = get_findspot_geojson(findspot)
        lat = geojson["features"][0]["geometry"]["coordinates"][1]
        lon = geojson["features"][0]["geometry"]["coordinates"][0]
        return (lat, lon)
    except IndexError:
        pass

    split_name = re.split(r"[ -]", findspot)
    for i in range(len(split_name)):
        findspot_alt = split_name[i]
        try:
            geojson = get_findspot_geojson(findspot_alt)
            lat = geojson["features"][0]["geometry"]["coordinates"][1]
            lon = geojson["features"][0]["geometry"]["coordinates"][0]
            # print("Found alternative:", findspot_alt, "| instead of:", findspot)
            return (lat, lon)
        except IndexError:
            pass

    # print("Not found:", findspot)
    return (0.0, 0.0)
