import logging
import boto3
from datetime import datetime
from config import S3_BUCKET_NAME, AWS_REGION, FILE_TYPES

logger = logging.getLogger(__name__)


def get_s3_client():
    """Get boto3 S3 client using environment credentials."""
    logger.debug(f"Creating S3 client for region: {AWS_REGION}")
    return boto3.client("s3", region_name=AWS_REGION)


def generate_s3_key(file_type: str, original_filename: str) -> str:
    """
    Generate S3 key for the uploaded file.
    
    Format: {file_type_prefix}/{timestamp}_{original_filename}
    """
    prefix = FILE_TYPES[file_type]["prefix"]
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    return f"{prefix}/{timestamp}_{original_filename}"


def upload_to_s3(file_content: bytes, file_type: str, original_filename: str) -> dict:
    """
    Upload file content to S3.
    
    Args:
        file_content: The file content as bytes
        file_type: The type of file being uploaded
        original_filename: The original name of the uploaded file
        
    Returns:
        Dict with s3_key and s3_url
    """
    logger.debug(f"upload_to_s3 called: file_type={file_type}, filename={original_filename}, size={len(file_content)} bytes")
    logger.debug(f"Target bucket: {S3_BUCKET_NAME}")
    
    s3_client = get_s3_client()
    s3_key = generate_s3_key(file_type, original_filename)
    logger.debug(f"Generated S3 key: {s3_key}")
    
    logger.debug(f"Calling put_object to bucket={S3_BUCKET_NAME}, key={s3_key}")
    s3_client.put_object(
        Bucket=S3_BUCKET_NAME,
        Key=s3_key,
        Body=file_content,
        ContentType="text/csv"
    )
    logger.debug("put_object completed successfully")
    
    s3_url = f"s3://{S3_BUCKET_NAME}/{s3_key}"
    
    return {
        "s3_key": s3_key,
        "s3_url": s3_url
    }

