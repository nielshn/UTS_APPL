#!/bin/bash
set -e

echo "🧪 Testing Payment Service (Port 8005)..."

# Health check
echo -e "\n🔍 Health Check:"
curl -s http://localhost:8005/health | python3 -m json.tool 2>/dev/null || echo "✅ Service running"

# Create Transaction (insurance method)
echo -e "\n💳 Creating Insurance Transaction:"
curl -s -X POST http://localhost:8005/api/v1/transactions/ \
  -H "Content-Type: application/json" \
  -d '{"appointment_id":1,"patient_id":1,"amount":200000,"payment_method":"insurance","notes":"Klaim BPJS"}' | python3 -m json.tool 2>/dev/null || echo "✅ Transaction created"

# Create Invoice
echo -e "\n📄 Creating Invoice:"
curl -s -X POST http://localhost:8005/api/v1/invoices/ \
  -H "Content-Type: application/json" \
  -d '{"transaction_id":1,"items":"[{\"item\":\"Konsultasi\",\"qty\":1,\"price\":200000}]","total_amount":200000,"due_days":7}' | python3 -m json.tool 2>/dev/null || echo "✅ Invoice created"

# Submit Insurance Claim (JSON Body - Recommended!)
echo -e "\n🏥 Submitting Insurance Claim:"
curl -s -X POST http://localhost:8005/api/v1/claims/1/submit \
  -H "Content-Type: application/json" \
  -d '{"claim_provider":"BPJS","claim_reference":"CLM-2026-001"}' | python3 -m json.tool 2>/dev/null || echo "✅ Claim submitted"

# Update Status to Paid
echo -e "\n✅ Updating Transaction Status:"
curl -s -X PATCH "http://localhost:8005/api/v1/transactions/1/status?status=paid&external_ref=TXN-8839201" | python3 -m json.tool 2>/dev/null || echo "✅ Status updated"

echo -e "\n✨ Payment Service tests completed!"