"""
Main application for displaying transit information on LED matrix.
Integrates Metro API, Google Maps API, and RGBMatrix display.
"""
import time
import json
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
from metro_api import MetroAPI
from led_display import LEDDisplay

try:
    import googlemaps
    GOOGLEMAPS_AVAILABLE = True
except ImportError:
    GOOGLEMAPS_AVAILABLE = False
    print("Warning: googlemaps library not installed. Google Maps features will be disabled.")


class TransitDisplay:
    """Main application class for transit display."""
    
    def __init__(self, config_file: str = 'config.json'):
        """
        Initialize the transit display application.
        
        Args:
            config_file: Path to configuration JSON file
        """
        load_dotenv()
        
        # Load configuration
        self.config = self._load_config(config_file)
        
        # Initialize APIs
        metro_api_key = os.getenv('LA_METRO_API_KEY') or self.config.get('metro_api_key')
        self.metro_api = MetroAPI(api_key=metro_api_key)
        
        google_maps_key = os.getenv('GOOGLE_MAPS_API_KEY') or self.config.get('google_maps_api_key')
        if GOOGLEMAPS_AVAILABLE and google_maps_key:
            self.gmaps = googlemaps.Client(key=google_maps_key)
        else:
            self.gmaps = None
            if not GOOGLEMAPS_AVAILABLE:
                print("Google Maps features disabled (library not installed)")
            elif not google_maps_key:
                print("Google Maps features disabled (no API key provided)")
        
        # Initialize display
        hardware_mapping = self.config.get('hardware_mapping', 'adafruit-hat')
        brightness = self.config.get('brightness', 50)
        self.display = LEDDisplay(hardware_mapping=hardware_mapping, brightness=brightness)
        
        # Get routes to monitor
        self.monitored_routes = self.config.get('monitored_routes', [])
        self.update_interval = self.config.get('update_interval', 30)  # seconds
        self.display_mode = self.config.get('display_mode', 'list')  # 'list' or 'single'
        
        # Get stop information if provided
        self.stop_id = self.config.get('stop_id')
        self.stop_location = self.config.get('stop_location')  # {'lat': float, 'lng': float}
    
    def _load_config(self, config_file: str) -> Dict:
        """Load configuration from JSON file."""
        default_config = {
            'monitored_routes': ['28', '66', '720', '20'],
            'update_interval': 30,
            'display_mode': 'list',
            'hardware_mapping': 'adafruit-hat',
            'brightness': 50
        }
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                print(f"Error loading config file: {e}. Using defaults.")
        
        return default_config
    
    def get_nearby_stop(self, location: Dict[str, float], route_ids: List[str]) -> Optional[str]:
        """
        Use Google Maps API to find the nearest transit stop.
        
        Args:
            location: Dictionary with 'lat' and 'lng' keys
            route_ids: List of route IDs to search for
            
        Returns:
            Stop ID if found, None otherwise
        """
        if not self.gmaps:
            return None
        
        try:
            # Use Places API to find nearby transit stations
            places_result = self.gmaps.places_nearby(
                location=(location['lat'], location['lng']),
                radius=500,  # 500 meters
                type='transit_station'
            )
            
            # Return first result's place_id (would need to map to GTFS stop_id)
            if places_result.get('results'):
                return places_result['results'][0].get('place_id')
        except Exception as e:
            print(f"Error finding nearby stop: {e}")
        
        return None
    
    def calculate_walking_time(self, origin: Dict[str, float], destination: Dict[str, float]) -> Optional[int]:
        """
        Calculate walking time between two locations using Google Maps.
        
        Args:
            origin: Dictionary with 'lat' and 'lng' keys
            destination: Dictionary with 'lat' and 'lng' keys
            
        Returns:
            Walking time in minutes, or None if unavailable
        """
        if not self.gmaps:
            return None
        
        try:
            directions_result = self.gmaps.directions(
                (origin['lat'], origin['lng']),
                (destination['lat'], destination['lng']),
                mode='walking'
            )
            
            if directions_result:
                duration = directions_result[0]['legs'][0]['duration']['value']  # in seconds
                return duration // 60  # convert to minutes
        except Exception as e:
            print(f"Error calculating walking time: {e}")
        
        return None
    
    def fetch_and_display(self):
        """Fetch transit data and update display."""
        try:
            # Get upcoming arrivals
            arrivals = self.metro_api.get_upcoming_arrivals(
                route_ids=self.monitored_routes,
                stop_id=self.stop_id
            )
            
            # Enrich with route type information
            for arrival in arrivals:
                route_info = self.metro_api.get_route_info(arrival['route_id'])
                arrival['route_type'] = route_info.get('route_type', 'Bus')
            
            # Display based on mode
            if self.display_mode == 'single' and arrivals:
                # Display single route with most detail
                next_arrival = arrivals[0]
                self.display.display_route_info(
                    route_num=next_arrival['route_num'],
                    minutes=next_arrival['minutes_until'],
                    route_type=next_arrival.get('route_type', 'Bus')
                )
            else:
                # Display list of upcoming arrivals
                self.display.display_arrivals(arrivals)
            
            return True
        except Exception as e:
            print(f"Error fetching/displaying data: {e}")
            self.display.display_message("Error", color=(255, 0, 0))
            return False
    
    def run(self):
        """Main application loop."""
        print("Starting Transit Display...")
        print(f"Monitoring routes: {self.monitored_routes}")
        print(f"Update interval: {self.update_interval} seconds")
        
        try:
            while True:
                self.fetch_and_display()
                time.sleep(self.update_interval)
        except KeyboardInterrupt:
            print("\nShutting down...")
            self.display.clear()
        except Exception as e:
            print(f"Fatal error: {e}")
            self.display.display_message("Fatal Error", color=(255, 0, 0))
            raise


def main():
    """Entry point for the application."""
    app = TransitDisplay()
    app.run()


if __name__ == '__main__':
    main()

