#!/bin/bash

echo "📊 APMS Data Monitoring Dashboard"
echo "================================="

# Check service status
echo "🔍 Service Status:"
docker compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"

echo -e "\n📈 Data Statistics:"
echo "Total Metrics: $(docker exec ls_postgres psql -U apms -d apms -t -c "SELECT COUNT(*) FROM metrics_raw;" 2>/dev/null || echo "N/A")"

echo "Sites: $(docker exec ls_postgres psql -U apms -d apms -t -c "SELECT COUNT(DISTINCT site_id) FROM metrics_raw;" 2>/dev/null || echo "N/A")"

echo "Edges: $(docker exec ls_postgres psql -U apms -d apms -t -c "SELECT COUNT(DISTINCT edge_id) FROM metrics_raw;" 2>/dev/null || echo "N/A")"

echo -e "\n📊 Recent Metrics (last 5):"
docker exec ls_postgres psql -U apms -d apms -c "
SELECT
  ts,
  site_id,
  edge_id,
  name,
  ROUND(val_num::numeric, 2) as value,
  unit
FROM metrics_raw
WHERE val_num IS NOT NULL
ORDER BY ts DESC
LIMIT 5;" 2>/dev/null || echo "No data available"

echo -e "\n📈 Metrics Distribution:"
docker exec ls_postgres psql -U apms -d apms -c "
SELECT
  name,
  COUNT(*) as count,
  ROUND(AVG(val_num)::numeric, 2) as avg_value
FROM metrics_raw
WHERE val_num IS NOT NULL
GROUP BY name
ORDER BY count DESC
LIMIT 10;" 2>/dev/null || echo "No data available"

echo -e "\n🔥 Recent Ingestor Activity:"
docker compose logs --no-log-prefix ingestor --tail=5 2>/dev/null || echo "No recent logs"

echo -e "\n⚠️  Health Check:"
# Check ingestor health
INGESTOR_HEALTH=$(docker inspect ls_ingestor --format='{{.State.Health.Status}}' 2>/dev/null || echo "unknown")
if [ "$INGESTOR_HEALTH" = "unhealthy" ]; then
    echo "❌ Ingestor is unhealthy - checking logs..."
    docker compose logs ingestor --tail=3
    echo "💡 Try: docker compose restart ingestor"
elif [ "$INGESTOR_HEALTH" = "healthy" ]; then
    echo "✅ All services healthy"
else
    echo "⚠️  Ingestor health: $INGESTOR_HEALTH"
fi

echo -e "\n💡 Quick Actions:"
echo "1. Run performance test: ./performance_test.sh"
echo "2. Start load test: ./load_test.sh"
echo "3. Generate custom data: cd tools && python custom_data_generator.py"
echo "4. View Grafana: http://localhost:3300"
echo "5. View EMQX: http://localhost:18085"
echo "6. Quick data generation: ./quick_data.sh 20"
echo "7. Restart unhealthy services: docker compose restart"
echo "8. Clear all data: docker compose down -v && docker compose up -d"
