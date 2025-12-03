# CHG Prototype CSV to S3 Upload Service

Flask service that validates CSV files and uploads them to S3.

## Configuration

Set the following environment variables:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `AWS_ACCESS_KEY_ID` | Yes | - | AWS IAM access key |
| `AWS_SECRET_ACCESS_KEY` | Yes | - | AWS IAM secret key |
| `S3_BUCKET_NAME` | Yes | - | Target S3 bucket name |
| `AWS_REGION` | No | `us-east-1` | AWS region |
| `MAX_FILE_SIZE_BYTES` | No | `10485760` (10MB) | Maximum file size |

## Supported File Types

- `device_inventory` - Device inventory CSV files
- `network_config` - Network configuration CSV files
- `user_list` - User list CSV files

## API

### Health Check
```
GET /health
```

### Upload CSV
```
POST /upload?file_type={type}
Authorization: Bearer {token}
Content-Type: multipart/form-data

file: {csv_file}
```

**Response (201):**
```json
{
  "message": "File uploaded successfully",
  "bytes_processed": 1024,
  "s3_url": "s3://bucket/device_inventory/20231201120000_file.csv"
}
```

See `openapi.yaml` for full API specification.

## Local Development

```bash
pip install -r requirements.txt
export S3_BUCKET_NAME=your-bucket
export AWS_ACCESS_KEY_ID=your-key
export AWS_SECRET_ACCESS_KEY=your-secret
python app.py
```

## Docker

```bash
docker build -t csv-to-s3-service .

docker run -p 8080:8080 \
  -e S3_BUCKET_NAME=your-bucket \
  -e AWS_ACCESS_KEY_ID=your-key \
  -e AWS_SECRET_ACCESS_KEY=your-secret \
  csv-to-s3-service
```
