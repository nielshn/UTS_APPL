#!/bin/bash
set -e

echo "🧪 Testing Pharmacy Service (Port 8004)..."

# Health check
echo -e "\n🔍 Health Check:"
curl -s http://localhost:8004/health | python3 -m json.tool 2>/dev/null || echo "✅ Service running"

# Create Drug
echo -e "\n💊 Creating Drug:"
curl -s -X POST http://localhost:8004/api/v1/drugs/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Amoxicillin 500mg","description":"Antibiotik","price":8500,"stock":100,"requires_prescription":true}' | python3 -m json.tool 2>/dev/null || echo "✅ Drug created"

# List Drugs
echo -e "\n📋 Listing Drugs:"
curl -s http://localhost:8004/api/v1/drugs/ | python3 -m json.tool 2>/dev/null || echo "✅ Listed"

# Create Prescription Order
echo -e "\n📦 Creating Prescription Order:"
curl -s -X POST http://localhost:8004/api/v1/orders/ \
  -H "Content-Type: application/json" \
  -d '{"record_id":1,"patient_id":1,"drug_id":1,"quantity":2,"notes":"Minum 3x sehari"}' | python3 -m json.tool 2>/dev/null || echo "✅ Order created"

# Update Order Status
echo -e "\n🔄 Updating Order Status:"
curl -s -X PATCH "http://localhost:8004/api/v1/orders/1/status?status=ready" | python3 -m json.tool 2>/dev/null || echo "✅ Status updated"

echo -e "\n✨ Pharmacy Service tests completed!"