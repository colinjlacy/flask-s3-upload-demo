import os

# File size limit in bytes (default: 10MB)
MAX_FILE_SIZE_BYTES = int(os.environ.get("MAX_FILE_SIZE_BYTES", 10 * 1024 * 1024))

# S3 Configuration
S3_BUCKET_NAME = os.environ.get("S3_BUCKET_NAME")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

# Supported file types and their S3 prefixes
FILE_TYPES = {
    "device_inventory": {
        "prefix": "device_inventory",
        "description": "Device inventory CSV files"
    },
    "network_config": {
        "prefix": "network_config",
        "description": "Network configuration CSV files"
    },
    "user_list": {
        "prefix": "user_list",
        "description": "User list CSV files"
    }
}

