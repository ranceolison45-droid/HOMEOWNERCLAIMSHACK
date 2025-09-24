import csv
import json
from googlesearch import search
import requests
from urllib.parse import urlparse, unquote
import time

# ---- CONFIGURATION ----
GOOGLE_DORKS = [
    'site:state.gov "homeowner insurance" filetype:pdf',
    'site:naic.org "homeowners insurance" filetype:xls OR filetype:csv',
    'inurl:filing "homeowners insurance" filetype:pdf OR filetype:xls OR filetype:csv OR filetype:json',
    'intitle:homeowners insurance inurl:filing',
    '"homeowner insurance" "annual statement" filetype:pdf OR filetype:xlsx OR filetype:csv',
    '"homeowners insurance" "company filing" filetype:pdf OR filetype:docx OR filetype:xls',
    'inurl:insurance inurl:filing "homeowner" filetype:csv OR filetype:xls OR filetype:xlsx OR filetype:json',
    '"homeowners insurance" ("rate filing" OR "form filing") filetype:pdf OR filetype:xls OR filetype:csv',
    'site:insurance.ca.gov "homeowners insurance" filetype:pdf OR filetype:xls OR filetype:csv',
    'site:tdi.texas.gov "homeowners insurance" filetype:csv OR filetype:xls OR filetype:pdf',
    'site:doi.state.*.us "homeowners insurance" filetype:csv OR filetype:xls OR filetype:pdf'
]
MAX_RESULTS_PER_DORK = 10  # Set lower for testing, raise for more exhaustive results
OUTPUT_CSV = 'insurance_filings.csv'
OUTPUT_JSON = 'insurance_filings.json'

# ---- SCRIPT ----
def extract_filename_from_url(url):
    parsed = urlparse(url)
    return unquote(parsed.path.split('/')[-1])

def main():
    results = []
    for dork in GOOGLE_DORKS:
        print(f"Searching: {dork}")
        try:
            for result in search(dork, num_results=MAX_RESULTS_PER_DORK, lang="en"):
                # Basic metadata guessing from URL
                url = result
                filename = extract_filename_from_url(url)
                ext = filename.split('.')[-1].lower()
                # Try to extract state, company, or filing type from the URL or filename
                meta = {
                    "company_name": "",  # To be filled after downloading/processing the file
                    "filing_type": "",
                    "filing_date": "",
                    "document_url": url,
                    "state": "",
                    "active_or_historical": "",
                    "filename": filename,
                    "filetype": ext
                }
                # Simple heuristics
                if "annual" in filename.lower():
                    meta["filing_type"] = "Annual Statement"
                if "rate" in filename.lower():
                    meta["filing_type"] = "Rate Filing"
                if "historical" in filename.lower():
                    meta["active_or_historical"] = "historical"
                if "active" in filename.lower():
                    meta["active_or_historical"] = "active"
                if ".ca.gov" in url:
                    meta["state"] = "CA"
                elif ".tx.us" in url or ".texas.gov" in url:
                    meta["state"] = "TX"
                elif ".naic.org" in url:
                    meta["state"] = "Nationwide"
                # You can expand this logic!
                results.append(meta)
                time.sleep(1)  # To avoid being blocked by Google
        except Exception as e:
            print(f"Error during search for dork '{dork}': {e}")

    # Output CSV
    fieldnames = ["company_name", "filing_type", "filing_date", "document_url", "state", "active_or_historical", "filename", "filetype"]
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    print(f"Saved CSV: {OUTPUT_CSV}")

    # Output JSON
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    print(f"Saved JSON: {OUTPUT_JSON}")

if __name__ == "__main__":
    main()