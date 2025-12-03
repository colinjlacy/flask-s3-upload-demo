import pytest
from unittest.mock import MagicMock, patch


class TestS3Service:
    """Tests for S3 service functions."""

    def test_generate_s3_key_format(self):
        """S3 key should follow expected format."""
        from services.s3_service import generate_s3_key
        
        key = generate_s3_key("device_inventory", "test.csv")
        
        assert key.startswith("device_inventory/")
        assert key.endswith("_test.csv")
        # Check timestamp format (14 digits)
        parts = key.split("/")[1]
        timestamp = parts.split("_")[0]
        assert len(timestamp) == 14
        assert timestamp.isdigit()

    def test_generate_s3_key_different_file_types(self):
        """Different file types should have different prefixes."""
        from services.s3_service import generate_s3_key
        
        key1 = generate_s3_key("device_inventory", "test.csv")
        key2 = generate_s3_key("network_config", "test.csv")
        key3 = generate_s3_key("user_list", "test.csv")
        
        assert key1.startswith("device_inventory/")
        assert key2.startswith("network_config/")
        assert key3.startswith("user_list/")

    @patch("services.s3_service.boto3")
    def test_get_s3_client_uses_configured_region(self, mock_boto3):
        """S3 client should use configured region."""
        from services.s3_service import get_s3_client
        
        get_s3_client()
        
        mock_boto3.client.assert_called_once()
        call_kwargs = mock_boto3.client.call_args
        assert call_kwargs[0][0] == "s3"
        assert "region_name" in call_kwargs[1]

    @patch("services.s3_service.get_s3_client")
    @patch("services.s3_service.S3_BUCKET_NAME", "test-bucket")
    def test_upload_to_s3_calls_put_object(self, mock_get_client):
        """upload_to_s3 should call put_object with correct parameters."""
        from services.s3_service import upload_to_s3
        
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        content = b"test,data\n1,2"
        result = upload_to_s3(content, "device_inventory", "test.csv")
        
        mock_client.put_object.assert_called_once()
        call_kwargs = mock_client.put_object.call_args[1]
        assert call_kwargs["Bucket"] == "test-bucket"
        assert call_kwargs["Body"] == content
        assert call_kwargs["ContentType"] == "text/csv"
        assert "device_inventory/" in call_kwargs["Key"]

    @patch("services.s3_service.get_s3_client")
    @patch("services.s3_service.S3_BUCKET_NAME", "test-bucket")
    def test_upload_to_s3_returns_expected_result(self, mock_get_client):
        """upload_to_s3 should return s3_key and s3_url."""
        from services.s3_service import upload_to_s3
        
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        result = upload_to_s3(b"test", "device_inventory", "test.csv")
        
        assert "s3_key" in result
        assert "s3_url" in result
        assert result["s3_url"].startswith("s3://test-bucket/")
        assert result["s3_key"] in result["s3_url"]

