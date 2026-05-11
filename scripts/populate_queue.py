import pandas as pd
import boto3
import json

# =========================
# LOAD TEST DATA
# =========================

df = pd.read_csv("data/test_data.csv")

# =========================
# CREATE SQS CLIENT
# =========================

sqs = boto3.client("sqs")

queue_url = "https://sqs.us-east-1.amazonaws.com/273411164476/inference-queue"

# =========================
# SEND MESSAGES
# =========================

for index, row in df.iterrows():

    features = row.drop("target").tolist()

    payload = {
        "record_id": f"sample_{index}",
        "features": features
    }

    sqs.send_message(
        QueueUrl=queue_url,
        MessageBody=json.dumps(payload)
    )

    print(f"Sent sample_{index}")