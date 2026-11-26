import argparse
import base64
import bz2
import hashlib
import json
import os
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, db


DATA_DIR = Path("data/experiment")
KEY_PATH = Path("secrets/firebase-key.json")

DATABASE_URL = os.getenv(
    "FIREBASE_DATABASE_URL",
    "https://smart-home-iot-cgw-default-rtdb.europe-west1.firebasedatabase.app"
)

EXPERIMENT_ID = "days30-seed42"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def connect():
    cred = credentials.Certificate(str(KEY_PATH))

    return firebase_admin.initialize_app(
        cred,
        {"databaseURL": DATABASE_URL}
    )


def upload():
    original = (DATA_DIR / "clean.csv").read_bytes()
    compressed = (DATA_DIR / "clean.csv.bzip2").read_bytes()

    report = json.loads(
        (DATA_DIR / "report.json").read_text(encoding="utf-8")
    )

    if bz2.decompress(compressed) != original:
        raise ValueError("Compressed data integrity check failed")

    if report["seed"] != 42 or report["records"] != 43200:
        raise ValueError("Unexpected experiment configuration")

    payload = base64.b64encode(compressed).decode("ascii")

    metadata = {
        "records": report["records"],
        "seed": report["seed"],
        "compression": "bzip2",
        "original_bytes": len(original),
        "compressed_bytes": len(compressed),
        "encoded_bytes": len(payload),
        "sha256_original": sha256(original),
        "sha256_compressed": sha256(compressed)
    }

    reference = db.reference(f"/experiments/{EXPERIMENT_ID}")

    reference.set({
        "metadata": metadata,
        "report": report,
        "payload": payload
    })

    print("Firebase upload successful")
    print("Experiment:", EXPERIMENT_ID)
    print(json.dumps(metadata, indent=2))


def verify():
    reference = db.reference(f"/experiments/{EXPERIMENT_ID}")
    data = reference.get()

    if data is None:
        raise ValueError("Experiment not found")

    metadata = data["metadata"]

    compressed = base64.b64decode(
        data["payload"], validate=True
    )

    if sha256(compressed) != metadata["sha256_compressed"]:
        raise ValueError("Compressed SHA-256 mismatch")

    original = bz2.decompress(compressed)

    if sha256(original) != metadata["sha256_original"]:
        raise ValueError("Original SHA-256 mismatch")

    local = (DATA_DIR / "clean.csv").read_bytes()

    if original != local:
        raise ValueError("Local and remote data mismatch")

    print("Firebase download successful")
    print("Compressed SHA-256: OK")
    print("Original SHA-256: OK")
    print("Local and remote data: IDENTICAL")
    print("Records:", metadata["records"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["upload", "verify"])
    args = parser.parse_args()

    app = connect()

    try:
        if args.action == "upload":
            upload()
        else:
            verify()
    finally:
        firebase_admin.delete_app(app)


if __name__ == "__main__":
    main()
