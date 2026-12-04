import logging
from pipeline_core import validation as vd 
from pipeline_core import security as se 
from pipeline_core import ingest as ig 
import csv
from datetime import datetime
import json
# =====================================================================
# MODULE 4: DRIVER APPLICATION (main.py)
# =====================================================================
def main():
    logging.info("Starting Enterprise Customer Data Intake Pipeline.")
    print("=== SECURE CUSTOMER DATA INTAKE PIPELINE ===")

    raw_payloads = [
        {"customer_id": "c101", "name": "<b>Asha</b>", "city": "Delhi", "pin": "201310", "email": "ASHA@GMAIL.COM", "spend": "1250.00"},
        {"customer_id": "102", "name": "Rohan", "city": "Pune", "pin": "411001", "email": "rohan@gmail.com", "spend": "850.00"},
        {"customer_id": "C103", "name": "Meera", "city": "Noida", "pin": "201301", "email": "invalid_email_format", "spend": "2100.00"},
        {"customer_id": "C104", "name": "Kabir", "city": "Gurugram", "pin": "122001", "email": "kabir@gmail.com", "spend": "1500.75"}
    ]

    accepted_records = []
    rejected_count = 0

    for idx, item in enumerate(raw_payloads, start=1):
        try:
            clean_item = vd.sanitize_and_validate(item)
            accepted_records.append(clean_item)
            logging.info("Record #%d accepted: %s", idx, clean_item["customer_id"])
        except ig.InvalidRecordError as err:
            rejected_count += 1
            logging.warning("Record #%d rejected: %s", idx, err)
            print(f"[REJECTED] Record #{idx}: {err}")

    # Export clean CSV
    csv_file = se.safe_output_path("clean_customers.csv")
    fields = ["customer_id", "name", "city", "pin", "email", "spend"]
    with csv_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(accepted_records)

    # Export cryptographic manifest JSON
    csv_hash = se.compute_sha256(csv_file)
    manifest = {
        "timestamp": datetime.now().isoformat(),
        "total_records": len(raw_payloads),
        "accepted_count": len(accepted_records),
        "rejected_count": rejected_count,
        "csv_file": csv_file.name,
        "sha256_checksum": csv_hash
    }
    
    manifest_file = se.safe_output_path("intake_manifest.json")
    manifest_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"\nProcessing Completed: {len(accepted_records)} Accepted, {rejected_count} Rejected.")
    print("CSV Output Path:", csv_file.name)
    print("SHA-256 Checksum:", csv_hash)
    logging.info("Pipeline execution completed successfully.")

if __name__ == "__main__":
    main()