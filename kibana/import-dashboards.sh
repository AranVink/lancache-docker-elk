#!/bin/bash
set -e

KIBANA_URL="http://kibana:5601"
DASHBOARD_FILE="/kibana/dashboards/lancachenet-dashboards.ndjson"

KIBANA_USER="${KIBANA_USER:-elastic}"
KIBANA_PASSWORD="${KIBANA_PASSWORD}"

echo "Waiting for Kibana..."
until curl -s "$KIBANA_URL/api/status" -u "$KIBANA_USER:$KIBANA_PASSWORD" | grep -q '"overall":{"level":"available"'; do
  sleep 5
done

echo "Importing Kibana dashboards..."
curl -u "$KIBANA_USER:$KIBANA_PASSWORD" -X POST "$KIBANA_URL/api/saved_objects/_import?overwrite=true" \
  -H "kbn-xsrf: true" \
  --form file=@$DASHBOARD_FILE

echo "Dashboard import complete"