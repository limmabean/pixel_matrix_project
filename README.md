# Metro Transit LED Display

A Python application that displays real-time bus and train arrival information on a 64x64 RGB LED matrix display, designed to run on a Raspberry Pi.

## Features

- Real-time transit data from LA Metro API
- Displays upcoming bus and train arrivals
- 64x64 RGB LED matrix support using RGBMatrix library
- Google Maps API integration for location-based features
- Configurable route monitoring
- Multiple display modes (list view or single route detail)

## Hardware Requirements

- Raspberry Pi (Model 3 or newer recommended)
- 64x64 RGB LED Matrix Panel
- Adafruit RGB Matrix Bonnet or compatible HAT
- Power supply for both Raspberry Pi and LED matrix
- Internet connection for API access

## Software Requirements

- Raspberry Pi OS (or compatible Linux distribution)
- Python 3.7 or higher
- RGBMatrix library and dependencies

## Installation

### 1. Install RGBMatrix Library

On your Raspberry Pi, install the RGBMatrix library:

```bash
# Clone the repository
git clone https://github.com/hzeller/rpi-rgb-led-matrix.git
cd rpi-rgb-led-matrix

# Build the library
make

# Install Python bindings
sudo make install-python
```

For detailed installation instructions, see the [official RGBMatrix documentation](https://github.com/hzeller/rpi-rgb-led-matrix).

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Keys

Create a `.env` file in the project directory:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```
LA_METRO_API_KEY=your_metro_api_key_here
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
```

**Note:** The Metro API may not require an API key for public endpoints. The Google Maps API key is required if you want to use location-based features.

### 4. Configure Application Settings

Edit `config.json` to customize your display:

```json
{
  "monitored_routes": ["28", "66", "720", "20"],
  "update_interval": 30,
  "display_mode": "list",
  "hardware_mapping": "adafruit-hat",
  "brightness": 50,
  "stop_id": null,
  "stop_location": {
    "lat": 34.0518694,
    "lng": -118.2772607
  }
}
```

**Configuration Options:**
- `monitored_routes`: List of route numbers to monitor (e.g., ["28", "66", "720"])
- `update_interval`: How often to refresh data (in seconds)
- `display_mode`: "list" to show multiple upcoming arrivals, or "single" for detailed single route view
- `hardware_mapping`: Hardware mapping type ("adafruit-hat", "regular", etc.)
- `brightness`: Display brightness (0-100)
- `stop_id`: Optional GTFS stop ID to filter arrivals
- `stop_location`: Optional location coordinates for finding nearby stops

## Usage

### Running the Application

```bash
python transit_display.py
```

The application will:
1. Connect to the Metro API to fetch real-time transit data
2. Filter arrivals for your monitored routes
3. Display upcoming arrivals on the LED matrix
4. Update automatically based on your configured interval

### Development/Testing Without Hardware

If you don't have the LED matrix hardware available, the application will:
- Use RGBMatrixEmulator if installed (install with `pip install RGBMatrixEmulator`)
- Save display previews as PNG files for testing
- Print display information to the console

## Project Structure

```
.
├── transit_display.py    # Main application entry point
├── metro_api.py          # Metro API client
├── led_display.py        # LED matrix display handler
├── API.py                # Legacy API code (for reference)
├── config.json           # Application configuration
├── .env                  # API keys (create from .env.example)
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## API Information

### Metro API

The application prefers the LA Metro FastAPI endpoints and falls back to GTFS-RT when needed. Key FastAPI endpoints used:
- Vehicles: `GET /agencies/{agency_id}/vehicles`
- Trip detail by vehicle: `GET /agencies/{agency_id}/trip-detail/vehicle/{vehicle_id}`
- Trip detail by trip: `GET /agencies/{agency_id}/trip-detail/trip/{trip_id}`
- Stop predictions: `GET /agencies/{agency_id}/stops/{stop_id}/predictions`

For API documentation, see the Metro FastAPI docs: [api.metro.net/docs](https://api.metro.net/docs#/Real-Time%20data/get_trip_detail_by_vehicle__agency_id__trip_detail_vehicle__vehicle_id__get)

Fallback GTFS-RT endpoints (if FastAPI data is unavailable):
- `https://api.metro.net/gtfs/trip-updates` or `https://api.metro.net/gtfs-rt/trip-updates`
- `https://api.metro.net/gtfs/vehicle-positions` or `https://api.metro.net/gtfs-rt/vehicle-positions`

### Google Maps API

The Google Maps API is used for:
- Finding nearby transit stops
- Calculating walking times to stops
- Location-based route filtering

You'll need to enable the following APIs in Google Cloud Console:
- Places API
- Directions API
- Distance Matrix API (optional)

## Troubleshooting

### Display Not Working

1. **Check hardware connections**: Ensure the RGB Matrix HAT is properly connected
2. **Verify hardware mapping**: Try different values in `config.json` ("adafruit-hat", "regular", etc.)
3. **Adjust GPIO slowdown**: In `led_display.py`, try adjusting `options.gpio_slowdown` (1-4)
4. **Check permissions**: You may need to run with `sudo` for GPIO access

### API Errors

1. **Check internet connection**: The application requires internet access
2. **Verify API keys**: Ensure your `.env` file has valid API keys
3. **Check API quotas**: Google Maps API has usage limits
4. **Review error messages**: The application will display errors on the LED matrix

### Performance Issues

1. **Reduce update interval**: Increase `update_interval` in `config.json`
2. **Monitor fewer routes**: Reduce the number of routes in `monitored_routes`
3. **Lower brightness**: Reduce `brightness` setting to reduce power consumption

## License

This project is provided as-is for educational and personal use.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## Acknowledgments

- [rpi-rgb-led-matrix](https://github.com/hzeller/rpi-rgb-led-matrix) by Henner Zeller
- LA Metro for providing the GTFS-RT API
- Google Maps Platform

