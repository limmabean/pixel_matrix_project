"""
LED Matrix Display module for 64x64 RGB Matrix.
Handles rendering of transit information on the LED display.
"""
import time
from typing import List, Dict, Optional
from PIL import Image, ImageDraw, ImageFont
import os

# Try to import RGBMatrix, fall back to emulator for development
try:
    from rgbmatrix import RGBMatrix, RGBMatrixOptions
    USE_EMULATOR = False
except ImportError:
    try:
        from RGBMatrixEmulator import RGBMatrix, RGBMatrixOptions
        USE_EMULATOR = True
        print("Using RGBMatrixEmulator for development")
    except ImportError:
        print("Warning: RGBMatrix not available. Display will be simulated.")
        USE_EMULATOR = None


class LEDDisplay:
    """Manages the 64x64 LED matrix display."""
    
    def __init__(self, hardware_mapping: str = 'adafruit-hat', brightness: int = 50):
        """
        Initialize the LED matrix display.
        
        Args:
            hardware_mapping: Hardware mapping type (adafruit-hat, regular, etc.)
            brightness: Display brightness (0-100)
        """
        self.width = 64
        self.height = 64
        self.matrix = None
        self.font = None
        self.small_font = None
        
        if USE_EMULATOR is not None:
            options = RGBMatrixOptions()
            options.rows = 64
            options.cols = 64
            options.chain_length = 1
            options.parallel = 1
            options.hardware_mapping = hardware_mapping
            options.brightness = brightness
            options.gpio_slowdown = 2  # May need adjustment for stability
            
            self.matrix = RGBMatrix(options=options)
        
        # Try to load fonts
        self._load_fonts()
    
    def _load_fonts(self):
        """Load fonts for text rendering."""
        try:
            # Try to load system fonts
            font_paths = [
                '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
                '/System/Library/Fonts/Helvetica.ttc',
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    self.font = ImageFont.truetype(font_path, 12)
                    self.small_font = ImageFont.truetype(font_path, 8)
                    break
            
            # Fallback to default font if none found
            if not self.font:
                self.font = ImageFont.load_default()
                self.small_font = ImageFont.load_default()
        except Exception as e:
            print(f"Warning: Could not load fonts: {e}")
            self.font = ImageFont.load_default()
            self.small_font = ImageFont.load_default()
    
    def display_arrivals(self, arrivals: List[Dict], current_time: Optional[float] = None):
        """
        Display upcoming arrivals on the LED matrix.
        
        Args:
            arrivals: List of arrival dictionaries with route info
            current_time: Current timestamp (defaults to now)
        """
        if not arrivals:
            self.display_message("No arrivals")
            return
        
        # Create image
        image = Image.new('RGB', (self.width, self.height), (0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Display up to 4 upcoming arrivals
        y_offset = 2
        line_height = 15
        
        for i, arrival in enumerate(arrivals[:4]):
            route_num = arrival.get('route_num', '?')
            minutes = arrival.get('minutes_until', 0)
            route_type = arrival.get('route_type', 'Bus')
            
            # Choose color based on route type
            if route_type == 'Rail':
                color = (0, 255, 255)  # Cyan for rail
            else:
                color = (255, 255, 0)  # Yellow for bus
            
            # Draw route number
            route_text = f"{route_num}"
            draw.text((2, y_offset), route_text, font=self.font, fill=color)
            
            # Draw minutes until arrival
            if minutes < 60:
                time_text = f"{minutes}m"
            else:
                hours = minutes // 60
                mins = minutes % 60
                time_text = f"{hours}h{mins}m"
            
            # Right-align time text
            time_width = draw.textlength(time_text, font=self.small_font)
            draw.text((self.width - time_width - 2, y_offset + 2), 
                     time_text, font=self.small_font, fill=(255, 255, 255))
            
            y_offset += line_height
        
        # Update display
        if self.matrix:
            self.matrix.SetImage(image)
        else:
            # For development/testing without hardware
            image.save('display_preview.png')
            print(f"Display preview saved (no hardware connected)")
    
    def display_message(self, message: str, color: tuple = (255, 255, 255)):
        """
        Display a simple text message on the LED matrix.
        
        Args:
            message: Message to display
            color: RGB color tuple for text
        """
        image = Image.new('RGB', (self.width, self.height), (0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Center text
        text_width = draw.textlength(message, font=self.font)
        x = (self.width - text_width) // 2
        y = (self.height - 12) // 2
        
        draw.text((x, y), message, font=self.font, fill=color)
        
        if self.matrix:
            self.matrix.SetImage(image)
        else:
            image.save('display_preview.png')
            print(f"Display preview: {message}")
    
    def display_route_info(self, route_num: str, minutes: int, route_type: str = "Bus"):
        """
        Display information for a single route.
        
        Args:
            route_num: Route number
            minutes: Minutes until arrival
            route_type: Type of route (Bus or Rail)
        """
        image = Image.new('RGB', (self.width, self.height), (0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Choose color
        if route_type == 'Rail':
            color = (0, 255, 255)
        else:
            color = (255, 255, 0)
        
        # Large route number
        route_text = f"Route {route_num}"
        text_width = draw.textlength(route_text, font=self.font)
        x = (self.width - text_width) // 2
        draw.text((x, 10), route_text, font=self.font, fill=color)
        
        # Arrival time
        if minutes < 60:
            time_text = f"Arrives in {minutes} min"
        else:
            hours = minutes // 60
            mins = minutes % 60
            time_text = f"Arrives in {hours}h {mins}m"
        
        time_width = draw.textlength(time_text, font=self.small_font)
        x = (self.width - time_width) // 2
        draw.text((x, 35), time_text, font=self.small_font, fill=(255, 255, 255))
        
        if self.matrix:
            self.matrix.SetImage(image)
        else:
            image.save('display_preview.png')
            print(f"Display preview: {route_text} - {time_text}")
    
    def clear(self):
        """Clear the display."""
        image = Image.new('RGB', (self.width, self.height), (0, 0, 0))
        if self.matrix:
            self.matrix.SetImage(image)
    
    def __del__(self):
        """Cleanup when display is destroyed."""
        if self.matrix:
            self.clear()

