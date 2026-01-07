"""
Test script for the LED display without requiring full API setup.
Useful for testing display functionality before connecting to live APIs.
"""
from led_display import LEDDisplay
import time


def test_display():
    """Test the LED display with sample data."""
    print("Initializing display...")
    display = LEDDisplay()
    
    # Test 1: Display a simple message
    print("Test 1: Displaying message...")
    display.display_message("Testing", color=(0, 255, 0))
    time.sleep(3)
    
    # Test 2: Display sample arrivals
    print("Test 2: Displaying sample arrivals...")
    sample_arrivals = [
        {'route_num': '720', 'minutes_until': 5, 'route_type': 'Bus'},
        {'route_num': '28', 'minutes_until': 12, 'route_type': 'Bus'},
        {'route_num': 'B', 'minutes_until': 8, 'route_type': 'Rail'},
        {'route_num': '66', 'minutes_until': 20, 'route_type': 'Bus'},
    ]
    display.display_arrivals(sample_arrivals)
    time.sleep(5)
    
    # Test 3: Display single route info
    print("Test 3: Displaying single route info...")
    display.display_route_info('720', 5, 'Bus')
    time.sleep(3)
    
    # Test 4: Display rail route
    print("Test 4: Displaying rail route...")
    display.display_route_info('B', 3, 'Rail')
    time.sleep(3)
    
    # Clear display
    print("Clearing display...")
    display.clear()
    print("Test complete!")


if __name__ == '__main__':
    test_display()

