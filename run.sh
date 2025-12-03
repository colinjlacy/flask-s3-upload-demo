#!/bin/bash

# Environment variables - replace with actual values
AWS_ACCESS_KEY_ID=$AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY=$AWS_SECRET_ACCESS_KEY
S3_BUCKET_NAME="hwa-development-model-imports"
AWS_REGION="us-west-2"

# Build the Docker image
podman build -t csv-to-s3-service .

# Run in development mode with Flask debug enabled
podman run --rm -p 8080:8080 \
  -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
  -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
  -e S3_BUCKET_NAME="$S3_BUCKET_NAME" \
  -e AWS_REGION="$AWS_REGION" \
  csv-to-s3-service \
  python app.py

