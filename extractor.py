import os
from dotenv import load_dotenv
from typing import List, Optional

# Load environment variables from .env file
load_dotenv()
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# Define the strict schema we need for reconciliation
class InvoiceItem(BaseModel):
    item_number: int = Field(description="The line item index number")
    hs_code: str = Field(description="The Harmonized System customs code")
    description: str = Field(description="Description of the goods")
    quantity: int = Field(description="Quantity of items shipped")
    unit_price: float = Field(description="Price per individual unit")
    total_amount: float = Field(description="Total price for this line item")

class CommercialInvoiceSchema(BaseModel):
    invoice_number: str = Field(description="The unique identifier of the invoice")
    exporter_name: str = Field(description="Company selling the goods")
    importer_name: str = Field(description="Company buying the goods")
    total_gross_weight_kg: float = Field(description="Total gross weight explicitly stated on the invoice")
    currency: str = Field(description="Currency code used, e.g., USD, INR")
    items: List[InvoiceItem]

def extract_invoice_data(document_text: str) -> str:
    # Initialize the standard Gemini client (automatically picks up GEMINI_API_KEY from environment)
    client = genai.Client()
    
    prompt = """
    You are an expert customs compliance auditor. Analyze the provided text from a shipping document.
    Extract all matching fields precisely into the requested JSON schema. 
    If a field is missing, leave it blank or null. Do not hallucinate values.
    """

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[prompt, document_text],
        config=types.GenerateContentConfig(
            # Force the model to output valid JSON matching our Pydantic structure
            response_mime_type="application/json",
            response_schema=CommercialInvoiceSchema,
            temperature=0.0
        ),
    )
    return response.text

# --- Mock Data Generation for Testing ---
mock_chinese_invoice_text = """
ZHEJIANG LFP BATTERY CELL CO., LTD
INDUSTRIAL ZONE B, HANGZHOU, CHINA

COMMERCIAL INVOICE
Inv No: ZJ-2026-8891
Date: May 12, 2026

To: DELTA ENERGY SOLUTIONS PVT LTD
CHENNAI, INDIA

Description of Goods | HS Code | Qty | Unit Price (USD) | Total (USD)
----------------------------------------------------------------------
Prismatic LFP Cells 3.2V 280Ah | 8507.60.00 | 400 | 65.00 | 26000.00
Smart BMS 16S 200A Balanced   | 8537.10.00 |  20 | 45.00 |   900.00

TOTAL AMOUNT: 26,900.00 USD
TOTAL GROSS WEIGHT: 2240.00 KGS
PACKING: IN 10 WOODEN PALLETS
"""

if __name__ == "__main__":
    print("Sending mock document to Gemini Flash for structured extraction...")
    try:
        extracted_json = extract_invoice_data(mock_chinese_invoice_text)
        print("\n--- Extracted Standardized Data Output ---")
        print(extracted_json)
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please check that your GEMINI_API_KEY environment variable is set correctly.")
