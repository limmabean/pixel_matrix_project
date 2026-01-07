"""
Metro API client for fetching real-time transit data.
Handles trip updates and vehicle positions from LA Metro API.
"""
import requests
import time
from typing import List, Dict, Optional
from datetime import datetime


class MetroAPI:
    """Client for LA Metro Real-Time API (FastAPI) and GTFS-RT fallbacks."""
    
    def __init__(self, api_key: Optional[str] = None, agency_id: str = "lametro"):
        """
        Initialize Metro API client (FastAPI with GTFS-RT fallback).
        
        Args:
            api_key: Optional API key for Metro API (if required)
            agency_id: Metro agency identifier (default 'lametro')
        """
        self.api_key = api_key
        self.base_url = "https://api.metro.net"
        self.agency_id = agency_id
        self.headers = {}
        if api_key:
            self.headers["Authorization"] = api_key
            self.headers["Accept"] = "application/json"
        else:
            # Public endpoints generally do not require auth
            self.headers["Accept"] = "application/json"

    # ------------- Helpers -------------
    def _request(self, path: str, params: Optional[Dict] = None, timeout: int = 10) -> Dict:
        """Issue a GET request to Metro API FastAPI backend; return {} on failure."""
        url = f"{self.base_url}{path}"
        try:
            response = requests.get(url, headers=self.headers, params=params or {}, timeout=timeout)
            if response.status_code == 200:
                return response.json()
        except requests.exceptions.RequestException:
            pass
        return {}
    
    def get_trip_updates(self, route_ids: Optional[List[str]] = None) -> Dict:
        """
        Fetch real-time trip updates from Metro API.
        
        Args:
            route_ids: Optional list of route IDs to filter by
            
        Returns:
            Dictionary containing trip updates data
        """
        # Prefer FastAPI if available (JSON schema differs from GTFS-RT)
        # FastAPI may expose summarized trip data but if not present, fall back to GTFS-RT.
        # Fallback GTFS-RT endpoints
        endpoints = [
            f"{self.base_url}/gtfs/trip-updates",
            f"{self.base_url}/gtfs-rt/trip-updates",
            "https://api.goswift.ly/real-time/lametro/gtfs-rt-trip-updates?format=json",
        ]

        for url in endpoints:
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if route_ids and 'entity' in data:
                        filtered_entities = []
                        for entity in data.get('entity', []):
                            trip_update = entity.get('tripUpdate', {})
                            trip = trip_update.get('trip', {})
                            route_id = trip.get('routeId', '')
                            if any(rid in route_id for rid in route_ids):
                                filtered_entities.append(entity)
                        data['entity'] = filtered_entities
                    return data
            except requests.exceptions.RequestException:
                continue

        return {"header": {}, "entity": []}
    
    def get_vehicle_positions(self, route_ids: Optional[List[str]] = None) -> Dict:
        """
        Fetch real-time vehicle positions.
        
        Args:
            route_ids: Optional list of route IDs to filter by
            
        Returns:
            Dictionary containing vehicle positions data
        """
        # Prefer FastAPI endpoint: GET /agencies/{agency_id}/vehicles
        vehicles = self._request(f"/agencies/{self.agency_id}/vehicles")
        if vehicles and isinstance(vehicles, dict) and vehicles.get("vehicles"):
            # Normalize to GTFS-RT-like structure 'entity' for downstream compatibility
            entities = []
            for v in vehicles.get("vehicles", []):
                # Expect keys like: id, label, position{lat,lng}, trip{route_id,trip_id}, timestamp, stop_id, status
                entity = {
                    "id": str(v.get("id") or v.get("vehicle_id") or ""),
                    "vehicle": {
                        "trip": {
                            "tripId": str(v.get("trip_id") or ""),
                            "startDate": str(v.get("start_date") or ""),
                            "routeId": str(v.get("route_id") or ""),
                        },
                        "position": {
                            "latitude": v.get("position", {}).get("latitude") or v.get("lat"),
                            "longitude": v.get("position", {}).get("longitude") or v.get("lng"),
                            "bearing": v.get("bearing"),
                            "speed": v.get("speed"),
                        },
                        "currentStopSequence": v.get("current_stop_sequence"),
                        "currentStatus": v.get("status") or v.get("current_status"),
                        "timestamp": str(v.get("timestamp") or ""),
                        "stopId": str(v.get("stop_id") or ""),
                        "vehicle": {"id": str(v.get("id") or ""), "label": str(v.get("label") or "")},
                    },
                }
                entities.append(entity)

            if route_ids:
                filtered = []
                for e in entities:
                    route_id = e["vehicle"]["trip"].get("routeId", "")
                    if any(rid in route_id for rid in route_ids):
                        filtered.append(e)
                entities = filtered

            return {"header": {}, "entity": entities}

        # Fallback GTFS-RT endpoints if FastAPI unavailable
        endpoints = [
            f"{self.base_url}/gtfs/vehicle-positions",
            f"{self.base_url}/gtfs-rt/vehicle-positions",
            "https://api.goswift.ly/real-time/lametro/gtfs-rt-vehicle-positions?format=json",
        ]

        for url in endpoints:
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if route_ids and 'entity' in data:
                        filtered_entities = []
                        for entity in data.get('entity', []):
                            vehicle = entity.get('vehicle', {})
                            trip = vehicle.get('trip', {})
                            route_id = trip.get('routeId', '')
                            if any(rid in route_id for rid in route_ids):
                                filtered_entities.append(entity)
                        data['entity'] = filtered_entities
                    return data
            except requests.exceptions.RequestException:
                continue

        return {"header": {}, "entity": []}

    # ------------- New FastAPI endpoints -------------
    def get_trip_detail_by_vehicle(self, vehicle_id: str) -> Dict:
        """
        FastAPI: GET /agencies/{agency_id}/trip-detail/vehicle/{vehicle_id}
        Returns trip detail for a given vehicle.
        """
        return self._request(f"/agencies/{self.agency_id}/trip-detail/vehicle/{vehicle_id}")

    def get_trip_detail_by_trip(self, trip_id: str) -> Dict:
        """
        FastAPI: GET /agencies/{agency_id}/trip-detail/trip/{trip_id}
        Returns trip detail for a given trip.
        """
        return self._request(f"/agencies/{self.agency_id}/trip-detail/trip/{trip_id}")

    def get_stop_predictions(self, stop_id: str) -> Dict:
        """
        FastAPI: GET /agencies/{agency_id}/stops/{stop_id}/predictions
        Returns predictions (upcoming arrivals) for a stop if available.
        """
        return self._request(f"/agencies/{self.agency_id}/stops/{stop_id}/predictions")
    
    def get_upcoming_arrivals(self, route_ids: List[str], stop_id: Optional[str] = None) -> List[Dict]:
        """
        Get upcoming arrivals for specified routes.
        
        Args:
            route_ids: List of route IDs to check
            stop_id: Optional stop ID to filter by
            
        Returns:
            List of upcoming arrivals with route info and arrival time
        """
        # Prefer FastAPI predictions if stop_id is given
        if stop_id:
            predictions = self.get_stop_predictions(stop_id)
            arrivals: List[Dict] = []
            now = int(time.time())
            # Expected schema: {"predictions": [{route_id, trip_id, stop_id, arrival_time|arrival_timestamp, minutes, vehicle_id, ...}]}
            for p in predictions.get("predictions", []):
                route_id = str(p.get("route_id") or "")
                if route_ids and not any(rid in route_id for rid in route_ids):
                    continue
                # Prefer minutes if provided; otherwise compute from timestamp
                minutes_until: Optional[int] = None
                if p.get("minutes") is not None:
                    minutes_until = int(p.get("minutes"))
                elif p.get("arrival_time") or p.get("arrival_timestamp"):
                    ts = int(p.get("arrival_time") or p.get("arrival_timestamp"))
                    minutes_until = max(0, (ts - now) // 60)
                if minutes_until is None:
                    continue
                arrival_ts = int(p.get("arrival_time") or p.get("arrival_timestamp") or (now + minutes_until * 60))
                arrivals.append({
                    "route_id": route_id,
                    "route_num": self._extract_route_number(route_id),
                    "arrival_time": arrival_ts,
                    "minutes_until": minutes_until,
                    "stop_id": str(p.get("stop_id") or stop_id),
                    "trip_id": str(p.get("trip_id") or ""),
                })
            arrivals.sort(key=lambda x: x["arrival_time"])
            if arrivals:
                return arrivals[:10]
            # If no predictions, fall through to GTFS-RT

        # Fallback to GTFS-RT Trip Updates parsing
        trip_updates = self.get_trip_updates(route_ids)
        arrivals = []
        current_time = int(time.time())

        for entity in trip_updates.get('entity', []):
            trip_update = entity.get('tripUpdate', {})
            trip = trip_update.get('trip', {})
            if trip.get('scheduleRelationship') != 'SCHEDULED':
                continue
            route_id = trip.get('routeId', '')
            stop_time_updates = trip_update.get('stopTimeUpdate', [])
            for stop_update in stop_time_updates:
                if stop_id and stop_update.get('stopId') != stop_id:
                    continue
                arrival = stop_update.get('arrival', {})
                arrival_time = arrival.get('time')
                if arrival_time:
                    arrival_timestamp = int(arrival_time)
                    minutes_until = (arrival_timestamp - current_time) // 60
                    if minutes_until >= 0:
                        arrivals.append({
                            'route_id': route_id,
                            'route_num': self._extract_route_number(route_id),
                            'arrival_time': arrival_timestamp,
                            'minutes_until': minutes_until,
                            'stop_id': stop_update.get('stopId'),
                            'trip_id': trip.get('tripId')
                        })

        arrivals.sort(key=lambda x: x['arrival_time'])
        return arrivals[:10]
    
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

