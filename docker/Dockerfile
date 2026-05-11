FROM python:3.10

WORKDIR /app

COPY scripts/consumer.py .

RUN pip install boto3 scikit-learn==1.6.1 joblib

CMD ["python", "consumer.py"]