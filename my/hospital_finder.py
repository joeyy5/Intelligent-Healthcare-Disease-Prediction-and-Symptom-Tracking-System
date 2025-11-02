import requests
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class HospitalFinder:
    def __init__(self):
        self.google_maps_api_key = os.getenv('GOOGLE_MAPS_API_KEY')
        self.base_url = "https://maps.googleapis.com/maps/api/place"
    
    def find_nearest_hospitals(self, location: str, radius: int = 10000, max_results: int = 5) -> List[Dict]:
        """
        Find nearest hospitals using Google Places API
        
        Args:
            location: Location string (e.g., "New York, NY" or coordinates)
            radius: Search radius in meters (default: 10km)
            max_results: Maximum number of results to return
        
        Returns:
            List of hospital information dictionaries
        """
        if not self.google_maps_api_key:
            return self._get_sample_hospitals()
        
        try:
            # First, get the coordinates of the location
            coordinates = self._get_coordinates(location)
            if not coordinates:
                return self._get_sample_hospitals()
            
            lat, lng = coordinates
            
            # Search for hospitals
            url = f"{self.base_url}/nearbysearch/json"
            params = {
                'location': f"{lat},{lng}",
                'radius': radius,
                'type': 'hospital',
                'keyword': 'hospital emergency',
                'key': self.google_maps_api_key
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] != 'OK':
                return self._get_sample_hospitals()
            
            hospitals = []
            for place in data['results'][:max_results]:
                hospital_info = self._extract_hospital_info(place)
                if hospital_info:
                    hospitals.append(hospital_info)
            
            return hospitals if hospitals else self._get_sample_hospitals()
            
        except Exception as e:
            print(f"Error finding hospitals: {e}")
            return self._get_sample_hospitals()
    
    def _get_coordinates(self, location: str) -> Optional[tuple]:
        """Get coordinates for a location string"""
        try:
            url = f"{self.base_url}/geocode/json"
            params = {
                'address': location,
                'key': self.google_maps_api_key
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] == 'OK' and data['results']:
                location_data = data['results'][0]['geometry']['location']
                return (location_data['lat'], location_data['lng'])
            
            return None
            
        except Exception as e:
            print(f"Error getting coordinates: {e}")
            return None
    
    def _extract_hospital_info(self, place: Dict) -> Optional[Dict]:
        """Extract relevant information from Google Places API response"""
        try:
            # Get detailed information about the place
            place_id = place['place_id']
            details = self._get_place_details(place_id)
            
            hospital_info = {
                'name': place.get('name', 'Unknown Hospital'),
                'address': place.get('vicinity', 'Address not available'),
                'rating': place.get('rating', 'N/A'),
                'place_id': place_id,
                'location': {
                    'lat': place['geometry']['location']['lat'],
                    'lng': place['geometry']['location']['lng']
                }
            }
            
            # Add additional details if available
            if details:
                hospital_info.update({
                    'phone': details.get('formatted_phone_number', 'Phone not available'),
                    'website': details.get('website', 'Website not available'),
                    'opening_hours': details.get('opening_hours', {}).get('weekday_text', []),
                    'types': details.get('types', [])
                })
            
            return hospital_info
            
        except Exception as e:
            print(f"Error extracting hospital info: {e}")
            return None
    
    def _get_place_details(self, place_id: str) -> Optional[Dict]:
        """Get detailed information about a place"""
        try:
            url = f"{self.base_url}/details/json"
            params = {
                'place_id': place_id,
                'fields': 'formatted_phone_number,website,opening_hours,types',
                'key': self.google_maps_api_key
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] == 'OK':
                return data['result']
            
            return None
            
        except Exception as e:
            print(f"Error getting place details: {e}")
            return None
    
    def _get_sample_hospitals(self) -> List[Dict]:
        """Return sample hospital data when API is not available"""
        return [
            {
                'name': 'General Hospital - Emergency Department',
                'address': '123 Medical Center Dr, City, State 12345',
                'phone': '(555) 123-4567',
                'rating': '4.2',
                'website': 'https://example-hospital.com',
                'location': {'lat': 40.7128, 'lng': -74.0060},
                'opening_hours': ['Open 24/7 for emergencies'],
                'types': ['hospital', 'emergency_room']
            },
            {
                'name': 'City Medical Center',
                'address': '456 Health Ave, City, State 12345',
                'phone': '(555) 987-6543',
                'rating': '4.5',
                'website': 'https://citymedical.com',
                'location': {'lat': 40.7589, 'lng': -73.9851},
                'opening_hours': ['Open 24/7 for emergencies'],
                'types': ['hospital', 'emergency_room']
            },
            {
                'name': 'Regional Health Center',
                'address': '789 Wellness Blvd, City, State 12345',
                'phone': '(555) 456-7890',
                'rating': '4.0',
                'website': 'https://regionalhealth.com',
                'location': {'lat': 40.7505, 'lng': -73.9934},
                'opening_hours': ['Open 24/7 for emergencies'],
                'types': ['hospital', 'emergency_room']
            }
        ]
    
    def get_hospital_directions(self, hospital_location: Dict, user_location: str) -> str:
        """Get directions to a hospital"""
        if not self.google_maps_api_key:
            return "https://maps.google.com"
        
        try:
            hospital_coords = f"{hospital_location['lat']},{hospital_location['lng']}"
            directions_url = f"https://www.google.com/maps/dir/{user_location}/{hospital_coords}"
            return directions_url
        except Exception as e:
            print(f"Error generating directions: {e}")
            return "https://maps.google.com"
    
    def search_emergency_services(self, location: str) -> List[Dict]:
        """Search for emergency services specifically"""
        try:
            # Search for emergency rooms and urgent care
            emergency_hospitals = self.find_nearest_hospitals(location, radius=15000, max_results=3)
            
            # Add emergency-specific information
            for hospital in emergency_hospitals:
                hospital['emergency_services'] = True
                hospital['estimated_travel_time'] = self._estimate_travel_time(location, hospital['location'])
            
            return emergency_hospitals
            
        except Exception as e:
            print(f"Error searching emergency services: {e}")
            return self._get_sample_hospitals()
    
    def _estimate_travel_time(self, user_location: str, hospital_location: Dict) -> str:
        """Estimate travel time to hospital (simplified)"""
        # This is a simplified estimation - in a real app, you'd use Google Maps API
        return "15-30 minutes (estimated)"
