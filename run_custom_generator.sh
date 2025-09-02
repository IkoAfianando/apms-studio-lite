#!/bin/bash

echo "🎯 Starting Custom Realistic Data Generator..."
echo "📊 This will generate realistic manufacturing data with patterns"
echo "🔄 Runs continuously - Press Ctrl+C to stop"
echo ""

# Run the generator in Docker network
docker run --rm --network apms-studio-lite_default \
  -v $(pwd)/tools:/tools \
  python:3.11-slim \
  bash -c "
    pip install paho-mqtt python-dotenv > /dev/null 2>&1 &&
    cd /tools &&
    python custom_data_generator.py
  "
