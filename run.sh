#!/bin/bash
# Startup script for the transit display application

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the application
python transit_display.py

