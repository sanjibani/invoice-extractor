import streamlit as st
import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Load environment variables
load_dotenv()

# Force the page layout to be wide and clean
st.set_page_config(page_title="AI Customs Auditor", layout="wide")

# 1. Reuse our exact extraction schema
class InvoiceItem(BaseModel):
    item_number: int
    hs_code: str
    description: str
    quantity: int
    unit_price: float
    total_amount: float

class CommercialInvoiceSchema(BaseModel):
    invoice_number: str
    exporter_name: str
    importer_name: str
    total_gross_weight_kg: float
    currency: str
    items: list[InvoiceItem]

# 2. Define the extraction function using current active model
def extract_invoice_data(document_text: str):
    client = genai.Client()
    prompt = "Extract all matching fields precisely into the requested JSON schema."
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[prompt, document_text],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CommercialInvoiceSchema,
            temperature=0.0
        ),
    )
    return json.loads(response.text)

# --- Custom CSS for recording-friendly layout ---
st.markdown("""
<style>
    /* Trim left margin, push content away from the right (sticky notes zone) */
    .block-container {
        padding-left: 3rem !important;
        padding-right: 280px !important;
        padding-top: 2rem !important;
        padding-bottom: 200px !important;
        max-width: 100% !important;
    }
    /* Give the audit result messages extra top spacing */
    .stAlert {
        margin-top: 0.5rem !important;
        margin-bottom: 0.75rem !important;
    }
    /* Ensure the button has space around it */
    .stButton {
        margin-top: 1rem !important;
        margin-bottom: 1rem !important;
    }
</style>
""", unsafe_allow_html=True)

# --- UI Layout ---
st.title("⚓ Pre-Arrival Customs Document Auditor")
st.markdown("Automated cross-border verification engine to prevent port demurrage.")
st.write("---")


# Create two columns for inputs
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Raw Supplier Invoice (From Email/PDF)")
    mock_invoice = st.text_area(
        "Paste unstructured text here:",
        value="""ZHEJIANG LFP BATTERY CELL CO., LTD
COMMERCIAL INVOICE #ZJ-2026-8891
To: DELTA ENERGY SOLUTIONS PVT LTD
TOTAL GROSS WEIGHT: 2240.00 KGS
Items: Prismatic LFP Cells 3.2V 280Ah | Qty: 400 | Total: 26000.00 USD""",
        height=237
    )

with col2:
    st.subheader("2. Carrier Bill of Lading Data")
    bl_number = st.text_input("Bill of Lading #", value="MEDU-88291002")
    consignee = st.text_input("Consignee Name", value="DELTA ENERGY SOLUTIONS PVT LTD")
    # We deliberately pre-fill the common human typo (2204 instead of 2240)
    bl_weight = st.number_input("Total Gross Weight on BL (KGS)", value=2204.0)

# The single button that executes the entire business logic
if st.button("Run Automated Compliance Audit", type="primary"):
    
    with st.spinner("AI parsing unstructured invoice data..."):
        try:
            # Step A: Run the AI Extraction
            ci_data = extract_invoice_data(mock_invoice)
            
            st.write("---")
            st.subheader("📋 Audit Summary Report")
            
            # Step B: Run the Deterministic Reconciliation Engine
            ci_weight = ci_data.get("total_gross_weight_kg")
            ci_importer = ci_data.get("importer_name")
            
            discrepancies = []
            
            if ci_weight != bl_weight:
                discrepancies.append(
                    f"**WEIGHT MISMATCH:** Invoice states **{ci_weight} KGS**, but Bill of Lading states **{bl_weight} KGS** (Variance: {abs(ci_weight - bl_weight)} KGS)."
                )
            if ci_importer.lower() != consignee.lower():
                discrepancies.append(
                    f"**CONSIGNEE MISMATCH:** Invoice lists '{ci_importer}', but BL lists '{consignee}'."
                )
                
            # Render visual results based on business logic outcomes
            if discrepancies:
                st.error("❌ AUDIT FAILED: Discrepancies detected between source documents.")
                for issue in discrepancies:
                    st.markdown(f"⚠️ {issue}")
                st.warning("🚨 **Action Required:** Request an amended Draft Bill of Lading from the shipping line before vessel arrival to avoid JNPT port fines.")
            else:
                st.success("✅ AUDIT PASSED: Documents perfectly reconciled. Cleared for customs filing.")
                
        except Exception as e:
            st.error(f"Execution Error: {e}")
