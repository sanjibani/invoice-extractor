# AI Invoice Data Extractor

This project is a small but powerful data extraction pipeline. We are using AI (Google's Gemini model) to solve a very common real-world problem: **converting messy, unstructured documents into clean, structured data.**

Imagine you receive hundreds of commercial invoices every day from different suppliers in different formats. Manually reading each one and typing the data into a database or Excel sheet is slow and error-prone. This script automates that process.

## How It Works

Here is a breakdown of exactly what the code is doing:

### 1. Defining the "Blueprint" for our Data (Pydantic Models)
In the script, you'll see two classes: `InvoiceItem` and `CommercialInvoiceSchema` which use the **Pydantic** library. 
Think of these classes as a strict blueprint or checklist. We are telling the AI: *"I don't want a conversational summary of this document. I want exactly these fields: `invoice_number`, `exporter_name`, and a list of `items`. For each item, I want the `hs_code`, `quantity`, etc."*

### 2. The Extraction Engine (`extract_invoice_data`)
This is the core function of the script. It does the following:
* **Connects to Gemini:** It uses the API key we set up in the `.env` file to authenticate with Google's servers.
* **Sets the Rules (The Prompt):** It gives the AI a persona (`"You are an expert customs compliance auditor..."`) and tells it not to guess or "hallucinate" missing values.
* **Forces Structured Output:** The most important part is the `config`. By passing `response_schema=CommercialInvoiceSchema` and `response_mime_type="application/json"`, we are **forcing the AI to output raw JSON code** that perfectly matches our blueprint. We also set `temperature=0.0` to make the AI as factual and deterministic as possible (no creative writing).

### 3. The Test Data
At the bottom of the script, we provide a fake invoice (`mock_chinese_invoice_text`). It’s just raw text formatted to look like a shipping document, with an exporter in China and an importer in India, along with a table of battery parts.

### The Final Result
When we run the script, it sends the raw text and the blueprint to Gemini. Gemini "reads" the document, finds the relevant pieces of information, and maps them perfectly into our requested JSON format.

The result is clean data that you could instantly save to a database, send to an API, or write into an Excel spreadsheet without any human intervention!

## Setup and Usage

1. Create a `.env` file in the project root and add your Gemini API key:
   ```env
   GEMINI_API_KEY="your_api_key_goes_here"
   ```
2. Activate the virtual environment and run the script:
   ```bash
   source venv/bin/activate
   python extractor.py
   ```
