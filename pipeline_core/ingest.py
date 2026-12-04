import csv
import json
import logging
from pathlib import Path
from pipeline_core.validation import sanitize_and_validate_record, InvalidCustomerRecord

def process_and_export_csv(input_csv: Path, output_csv: Path):
    valid_records = []
    
    with input_csv.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=1):
            try:
                # Pass data through the validation layer
                clean_record = sanitize_and_validate_record(
                    row.get("cid", ""),
                    row.get("email", ""),
                    row.get("pin", ""),
                    row.get("name", ""),
                    row.get("spend", "")
                )
                valid_records.append(clean_record)
            except (ValueError, InvalidCustomerRecord) as e:
                logging.warning(f"Row {row_num} Rejected: {e}")

    fields = ["cid", "name", "email", "pin", "spend"]
    with output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(valid_records)
        
    return valid_records

def generate_json_summary(valid_records, output_file_name: str, summary_json: Path):
    summary_payload = {
        "status": "Success",
        "valid_records_count": len(valid_records),
        "output_file": output_file_name
    }
    summary_json.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")