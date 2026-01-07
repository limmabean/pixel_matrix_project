"""
Metro API client for fetching real-time transit data.
Handles trip updates and vehicle positions from LA Metro API.
"""
import requests
import time
from typing import List, Dict, Optional
from datetime import datetime


class MetroAPI:
    """Client for LA Metro GTFS-RT API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Metro API client.
        
        Args:
            api_key: Optional API key for Metro API (if required)
        """
        self.api_key = api_key
        self.base_url = "https://api.metro.net"
        self.headers = {}
        if api_key:
            self.headers["Authorization"] = api_key
            self.headers["Accept"] = "application/json"
    
    def get_trip_updates(self, route_ids: Optional[List[str]] = None) -> Dict:
        """
        Fetch real-time trip updates from Metro API.
        
        Args:
            route_ids: Optional list of route IDs to filter by
            
        Returns:
            Dictionary containing trip updates data
        """
        # Try different possible endpoint formats
        endpoints = [
            f"{self.base_url}/gtfs/trip-updates",
            f"{self.base_url}/gtfs-rt/trip-updates",
            "https://api.goswift.ly/real-time/lametro/gtfs-rt-trip-updates?format=json"
        ]
        
        for url in endpoints:
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    
                    # Filter by route_ids if provided
                    if route_ids and 'entity' in data:
                        filtered_entities = []
                        for entity in data.get('entity', []):
                            trip_update = entity.get('tripUpdate', {})
                            trip = trip_update.get('trip', {})
                            route_id = trip.get('routeId', '')
                            
                            # Check if route_id matches any in our list
                            if any(rid in route_id for rid in route_ids):
                                filtered_entities.append(entity)
                        
                        data['entity'] = filtered_entities
                    
                    return data
            except requests.exceptions.RequestException:
                continue
        
        print("Error: Could not fetch trip updates from any endpoint")
        return {"header": {}, "entity": []}
    
    def get_vehicle_positions(self, route_ids: Optional[List[str]] = None) -> Dict:
        """
        Fetch real-time vehicle positions from Metro API.
        
        Args:
            route_ids: Optional list of route IDs to filter by
            
        Returns:
            Dictionary containing vehicle positions data
        """
        # Try different possible endpoint formats
        endpoints = [
            f"{self.base_url}/gtfs/vehicle-positions",
            f"{self.base_url}/gtfs-rt/vehicle-positions",
            "https://api.goswift.ly/real-time/lametro/gtfs-rt-vehicle-positions?format=json"
        ]
        
        for url in endpoints:
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    
                    # Filter by route_ids if provided
                    if route_ids and 'entity' in data:
                        filtered_entities = []
                        for entity in data.get('entity', []):
                            vehicle = entity.get('vehicle', {})
                            trip = vehicle.get('trip', {})
                            route_id = trip.get('routeId', '')
                            
                            # Check if route_id matches any in our list
                            if any(rid in route_id for rid in route_ids):
                                filtered_entities.append(entity)
                        
                        data['entity'] = filtered_entities
                    
                    return data
            except requests.exceptions.RequestException:
                continue
        
        print("Error: Could not fetch vehicle positions from any endpoint")
        return {"header": {}, "entity": []}
    
    def get_upcoming_arrivals(self, route_ids: List[str], stop_id: Optional[str] = None) -> List[Dict]:
        """
        Get upcoming arrivals for specified routes.
        
        Args:
            route_ids: List of route IDs to check
            stop_id: Optional stop ID to filter by
            
        Returns:
            List of upcoming arrivals with route info and arrival time
        """
        trip_updates = self.get_trip_updates(route_ids)
        arrivals = []
        current_time = int(time.time())
        
        for entity in trip_updates.get('entity', []):
            trip_update = entity.get('tripUpdate', {})
            trip = trip_update.get('trip', {})
            
            # Only process scheduled trips
            if trip.get('scheduleRelationship') != 'SCHEDULED':
                continue
            
            route_id = trip.get('routeId', '')
            stop_time_updates = trip_update.get('stopTimeUpdate', [])
            
            for stop_update in stop_time_updates:
                # Filter by stop_id if provided
                if stop_id and stop_update.get('stopId') != stop_id:
                    continue
                
                arrival = stop_update.get('arrival', {})
                arrival_time = arrival.get('time')
                
                if arrival_time:
                    arrival_timestamp = int(arrival_time)
                    minutes_until = (arrival_timestamp - current_time) // 60
                    
                    # Only include future arrivals
                    if minutes_until >= 0:
                        arrivals.append({
                            'route_id': route_id,
                            'route_num': self._extract_route_number(route_id),
                            'arrival_time': arrival_timestamp,
                            'minutes_until': minutes_until,
                            'stop_id': stop_update.get('stopId'),
                            'trip_id': trip.get('tripId')
                        })
        
        # Sort by arrival time
        arrivals.sort(key=lambda x: x['arrival_time'])
        return arrivals[:10]  # Return top 10 upcoming arrivals
    
    def _extract_route_number(self, route_id: str) -> str:
        """Extract route number from route ID (e.g., '720-13168' -> '720')."""
        if '-' in route_id:
            return route_id.split('-')[0]
        return route_id
    
    def get_route_info(self, route_id: str) -> Dict:
        """
        Get information about a specific route.
        
        Args:
            route_id: Route ID to get info for
            
        Returns:
            Dictionary with route information
        """
        # This would typically come from static GTFS data
        # For now, return basic info extracted from route_id
        route_num = self._extract_route_number(route_id)
        return {
            'route_id': route_id,
            'route_num': route_num,
            'route_type': 'Bus' if route_id.startswith(('2', '3', '4', '5', '6', '7')) else 'Rail'
        }

