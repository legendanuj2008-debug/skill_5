from pathlib import Path

# [CUSTOM DOMAIN EXCEPTION]
class InvalidCustomerRecord(Exception):
    """Raised when a customer record breaks required business rules."""
    pass

def validate_and_process_customer(record: dict) -> bool:
    required_fields = ("customer_id", "name", "spend")
    missing = [key for key in required_fields if not record.get(key, "").strip()]
    if missing:
        raise InvalidCustomerRecord(f"Missing mandatory fields: {', '.join(missing)}")
    
    try:
        spend = float(record["spend"])
        if spend < 0:
            raise InvalidCustomerRecord(f"Negative spend value rejected: {spend}")
    except ValueError:
        raise InvalidCustomerRecord(f"Invalid non-numeric spend string: '{record['spend']}'")
    
    return True

# Test cases simulating data intake processing
test_records = [
    {"customer_id": "C101", "name": "Asha", "spend": "1200.50"},
    {"customer_id": "C102", "name": "", "spend": "850.00"},
    {"customer_id": "C103", "name": "Meera", "spend": "-50.00"},
    {"customer_id": "C104", "name": "Kabir", "spend": "INVALID_SPEND"}
]

print("--- STARTING CUSTOMER RECORD VALIDATION ---")
for idx, rec in enumerate(test_records, start=1):
    try:
        validate_and_process_customer(rec)
    except InvalidCustomerRecord as err:
        print(f"Record #{idx} [REJECTED]: {err}")
    else:
        print(f"Record #{idx} [ACCEPTED]: {rec['customer_id']} ({rec['name']})")
    finally:
        print(f"Record #{idx} validation completed.\n")
