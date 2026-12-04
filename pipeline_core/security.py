import hashlib
import logging
from pathlib import Path

# Setup logging configuration
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

BASE_DIR = Path("customer_pipeline/secure_output").resolve()
BASE_DIR.mkdir(parents=True, exist_ok=True)

# [SECURE FILE HANDLING: PATH BOUNDARY GUARD]
def get_safe_output_path(filename: str) -> Path:
    if Path(filename).name != filename:
        raise ValueError("[Security Alert] Directory components not allowed in filename!")
    candidate = (BASE_DIR / filename).resolve()
    if candidate.parent != BASE_DIR:
        raise ValueError("[Security Alert] Path traversal attempt blocked!")
    return candidate

# [CRYPTO INTEGRITY: SHA-256 DIGEST CALCULATOR]
def compute_sha256(filepath: Path) -> str:
    hasher = hashlib.sha256()
    with filepath.open("rb") as f:
        while chunk := f.read(4096):
            hasher.update(chunk)
    return hasher.hexdigest()

# Execute Secure File Writing and Hashing
try:
    logging.info("Starting secure file export operation.")
    target_file = get_safe_output_path("customer_audit.txt")
    
    # Write verified records
    target_file.write_text("C101,Jayant,Delhi,1200.50\nC103,Meera,Noida,2100.00\n", encoding="utf-8")
    logging.info("File successfully written to %s", target_file.name)
    
    # Compute initial hash
    initial_hash = compute_sha256(target_file)
    print("Secure File Path:", target_file.name)
    print("Original SHA-256 Hash:", initial_hash)
    
    # Simulate integrity verification
    current_hash = compute_sha256(target_file)
    if current_hash == initial_hash:
        print("Integrity Status: VERIFIED (PASSED)")
        logging.info("Integrity check PASSED for %s", target_file.name)
    else:
        print("Integrity Status: TAMPERED (FAILED)")
        logging.warning("Integrity check FAILED for %s", target_file.name)
        
    # Testing Path Traversal Guard
    print("\n--- TESTING PATH TRAVERSAL GUARD ---")
    try:
        bad_path = get_safe_output_path("../outside_file.txt")
    except ValueError as sec_err:
        print("Guard Triggered:", sec_err)
        logging.warning("Security boundary violation prevented.")

except Exception as err:
    logging.exception("Pipeline operation encountered failure.")
