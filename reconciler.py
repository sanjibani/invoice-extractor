import json

def run_customs_audit(ci_json_string, bl_data):
    print("Initiating automated customs document reconciliation...\n")
    
    # Parse the extracted CI data
    ci_data = json.loads(ci_json_string)
    
    discrepancies = []
    
    # 1. Audit Gross Weight
    ci_weight = ci_data.get("total_gross_weight_kg")
    bl_weight = bl_data.get("total_gross_weight_kg")
    
    if ci_weight != bl_weight:
        discrepancies.append(
            f"[CRITICAL] WEIGHT MISMATCH: Commercial Invoice states {ci_weight} KGS, "
            f"but Bill of Lading states {bl_weight} KGS. "
            f"Variance: {abs(ci_weight - bl_weight)} KGS."
        )
        
    # 2. Audit Importer Name matching (Strict compliance check)
    ci_importer = ci_data.get("importer_name")
    bl_consignee = bl_data.get("consignee_name")
    
    if ci_importer.lower() != bl_consignee.lower():
        discrepancies.append(
            f"[WARNING] CONSIGNEE MISMATCH: CI bills to '{ci_importer}', "
            f"but BL is consigned to '{bl_consignee}'."
        )

    # Output the final audit report
    print("--- CUSTOMS RECONCILIATION REPORT ---")
    if discrepancies:
        print("❌ AUDIT FAILED. DISCREPANCIES DETECTED:")
        for issue in discrepancies:
            print(f"  -> {issue}")
        print("\nACTION REQUIRED: Request amended Bill of Lading from shipping line before vessel arrival.")
    else:
        print("✅ AUDIT PASSED. Documents perfectly reconciled. Cleared for customs filing.")


# --- Mock Data to Run the Engine ---

# 1. The exact output you just generated from the extractor.py script
extracted_ci_output = """
{
  "invoice_number": "ZJ-2026-8891",
  "exporter_name": "ZHEJIANG LFP BATTERY CELL CO., LTD",
  "importer_name": "DELTA ENERGY SOLUTIONS PVT LTD",
  "total_gross_weight_kg": 2240.00,
  "currency": "USD",
  "items": []
}
"""

# 2. A mock Bill of Lading with an intentional typo (2204 instead of 2240)
mock_bill_of_lading_data = {
    "bl_number": "MEDU-88291002",
    "carrier": "MSC",
    "consignee_name": "DELTA ENERGY SOLUTIONS PVT LTD",
    "total_gross_weight_kg": 2204.00  # The intentional human typo
}

if __name__ == "__main__":
    run_customs_audit(extracted_ci_output, mock_bill_of_lading_data)
