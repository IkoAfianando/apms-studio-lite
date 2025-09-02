#!/bin/bash

echo "📤 Quick Batch Data Generator"
echo "============================="

# Configuration
COUNT=${1:-10}  # Default 10 messages if no argument provided
SITES=("plantA" "plantB" "plantC")
EDGES=("edge01" "edge02" "edge03" "edge04")

echo "Sending $COUNT messages..."

for ((i=1; i<=COUNT; i++)); do
    site=${SITES[$RANDOM % ${#SITES[@]}]}
    edge=${EDGES[$RANDOM % ${#EDGES[@]}]}

    # Generate random metrics
    cycle_time=$((RANDOM % 150 + 50))
    temperature=$((RANDOM % 40 + 20))
    efficiency=$((RANDOM % 20 + 80))

    docker run --rm --network apms-studio-lite_default \
      efrecon/mqtt-client pub -h emqx -t apms/v1/$site/$edge/machine \
      -m "{\"ts\":\"2025-09-02T$(date +%H:%M:%S)Z\",\"site_id\":\"$site\",\"edge_id\":\"$edge\",\"source\":\"machine\",\"metrics\":[{\"name\":\"cycle_time_s\",\"value\":$cycle_time,\"unit\":\"s\"},{\"name\":\"temperature_c\",\"value\":$temperature,\"unit\":\"°C\"},{\"name\":\"efficiency_pct\",\"value\":$efficiency,\"unit\":\"%\"}]}"

    echo "📤 Message $i/$COUNT sent to $site/$edge"
    sleep 0.2
done

echo "✅ Batch generation completed!"
echo "Check Grafana dashboard: http://localhost:3300"
