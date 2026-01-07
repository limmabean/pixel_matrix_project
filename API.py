import requests
from dotenv import load_dotenv
import time 
import os
import pandas as pd

load_dotenv()
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY')
LA_METRO_API_KEY = os.getenv("LA_METRO_API_KEY")

def get_distance_matrix(origins, destinations, mode='driving', units='metric'):
    """
    Query the Google Distance Matrix API to get distance and duration information.
    """
    
    # Base URL for Google Distance Matrix API
    base_url = 'https://maps.googleapis.com/maps/api/distancematrix/json'
    
    # Convert coordinates to a string format required by the API
    origins_str = ""
    for i in origins:
        origins_str = origins_str + str(i[0]) + "," + str(i[1]) + "|"
    origins_str = origins_str[:-3]

    destinations_str = ""
    for i in destinations:
        destinations_str = destinations_str + str(i[0]) + "," + str(i[1]) + "|"
    destinations_str = destinations_str[:-3]
    
    # Construct the parameters for the request
    params = {
        'origins': origins_str,
        'destinations': destinations_str,
        'mode': mode,
        'units': units,
        'key': GOOGLE_MAPS_API_KEY
    }
    
    # Make the API request
    response = requests.get(base_url, params=params)
    
    # Check if the response is successful
    if response.status_code == 200:
        data = response.json()
        return data
    else:
        # Print the error message if the request fails
        raise Exception(f"Error: Unable to fetch data from Google Distance Matrix API. Status code: {response.status_code}")
    
def get_next_bus_loc(bus_lines):
    base_url = "https://api.goswift.ly/real-time/lametro/gtfs-rt-vehicle-positions?format=json"
    la_metro_headers = {
        "Authorization": LA_METRO_API_KEY,
        "Accept": "application/json, application/json; charset=utf-8",
    }
    response = requests.get(base_url, headers=la_metro_headers)
    # Check if the response is successful
    if response.status_code == 200:
        data = response.json()
        
        return data
    else:
        # Print the error message if the request fails
        raise Exception(f"Error: Unable to fetch data from Google Distance Matrix API. Status code: {response.status_code}")
    

    

def get_next_train(train_lines):
    print("")

def bus_api_loop (home_address_coords=[[34.0518694, -118.2772607]] , bus_lines=[28, 66, 720, 20]):
    origins = [[34.042039,-118.264451]]
    
    # Get the distance matrix
    result = get_distance_matrix(origins, home_address_coords)

    print(result)
    return(result)

def main():
    home_address_coords = [[34.0518694, -118.2772607]]
    bus_lines = [28, 66, 720]
    train_lines = ['B', 'D']
    get_next_bus_loc(bus_lines)
    # bus_api_loop(home_address_coords, bus_lines)

if __name__ == '__main__':
    main()


