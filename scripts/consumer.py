import boto3
import json
import time
import joblib

from datetime import datetime

print("STEP 1: starting consumer")

# =========================
# AWS CLIENTS
# =========================

sqs = boto3.client("sqs", region_name="us-east-1")
s3  = boto3.client("s3", region_name="us-east-1")

bucket_name = "async-ai-pipeline-nolan"

queue_url = "https://sqs.us-east-1.amazonaws.com/273411164476/inference-queue"

# =========================
# DOWNLOAD MODEL
# =========================

print("STEP 2: downloading model")

s3.download_file(
    bucket_name,
    "models/model.pkl",
    "model.pkl"
)

# =========================
# LOAD MODEL
# =========================

model = joblib.load("model.pkl")

print("STEP 3: model loaded")

# =========================
# INFINITE WORKER LOOP
# =========================

while True:

    response = sqs.receive_message(
        QueueUrl=queue_url,
        MaxNumberOfMessages=1,
        WaitTimeSeconds=10
    )

    messages = response.get("Messages", [])

    if not messages:
        print("No messages...")
        time.sleep(5)
        continue

    for message in messages:

        body = json.loads(message["Body"])

        record_id = body["record_id"]

        features = body["features"]

        prediction = int(model.predict([features])[0])

        result = {
            "record_id": record_id,
            "prediction": prediction,
            "timestamp": datetime.utcnow().isoformat()
        }

        filename = f"/tmp/{record_id}.json"

        with open(filename, "w") as f:
            json.dump(result, f)

        s3.upload_file(
            filename,
            bucket_name,
            f"predictions/{record_id}.json"
        )

        sqs.delete_message(
            QueueUrl=queue_url,
            ReceiptHandle=message["ReceiptHandle"]
        )

        print(f"Processed {record_id}")