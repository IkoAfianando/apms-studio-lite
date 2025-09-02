#!/bin/bash

echo "🚀 Starting APMS Performance Test..."

# Configuration
MESSAGES=1000
CONCURRENT=10
SITES=("plantA" "plantB" "plantC")
EDGES=("edge01" "edge02" "edge03" "edge04")

echo "📊 Sending $MESSAGES messages with $CONCURRENT concurrent publishers..."

# Function to send messages
send_message() {
    local site=$1
    local edge=$2
    local msg_id=$3

    docker run --rm --network apms-studio-lite_default \
      efrecon/mqtt-client pub -h emqx -t apms/v1/$site/$edge/machine \
      -m "{\"ts\":\"2025-09-02T$(date +%H:%M:%S)Z\",\"site_id\":\"$site\",\"edge_id\":\"$edge\",\"source\":\"machine\",\"metrics\":[{\"name\":\"cycle_time_s\",\"value\":$((RANDOM % 150 + 75)),\"unit\":\"s\"},{\"name\":\"temperature_c\",\"value\":$((RANDOM % 40 + 20)),\"unit\":\"°C\"},{\"name\":\"efficiency_pct\",\"value\":$((RANDOM % 20 + 80)),\"unit\":\"%\"}]}"
}

# Send messages concurrently
for ((i=1; i<=MESSAGES; i++)); do
    site=${SITES[$RANDOM % ${#SITES[@]}]}
    edge=${EDGES[$RANDOM % ${#EDGES[@]}]}

    send_message $site $edge $i &

    # Control concurrency
    if (( i % CONCURRENT == 0 )); then
        wait
        echo "📤 Sent batch $((i/CONCURRENT)) ($i/$MESSAGES messages)"
    fi
done

wait
echo "✅ Performance test completed!"
