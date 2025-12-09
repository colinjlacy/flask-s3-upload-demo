import io
import pytest


class TestHealthCheck:
    """Tests for the health check endpoint."""

    def test_health_check_returns_200(self, client):
        """Health check should return 200 with healthy status."""
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json == {"status": "healthy"}


class TestUploadEndpoint:
    """Tests for the upload endpoint."""

    def test_missing_file_type_returns_400(self, client, sample_csv_content):
        """Request without file_type parameter should return 400."""
        data = {"file": (io.BytesIO(sample_csv_content), "test.csv")}
        response = client.post("/upload", data=data, content_type="multipart/form-data")
        
        assert response.status_code == 400
        assert "Missing required query parameter: file_type" in response.json["error"]

    def test_invalid_file_type_returns_400(self, client, sample_csv_content):
        """Request with invalid file_type should return 400."""
        data = {"file": (io.BytesIO(sample_csv_content), "test.csv")}
        response = client.post(
            "/upload?file_type=invalid_type",
            data=data,
            content_type="multipart/form-data"
        )
        
        assert response.status_code == 400
        assert "Invalid file_type" in response.json["error"]
        assert "valid_types" in response.json

    def test_missing_file_returns_400(self, client):
        """Request without file should return 400."""
        response = client.post("/upload?file_type=device_inventory")
        
        assert response.status_code == 400
        assert "No file provided" in response.json["error"]

    def test_empty_filename_returns_400(self, client):
        """Request with empty filename should return 400."""
        data = {"file": (io.BytesIO(b"test"), "")}
        response = client.post(
            "/upload?file_type=device_inventory",
            data=data,
            content_type="multipart/form-data"
        )
        
        assert response.status_code == 400
        assert "No file selected" in response.json["error"]

    def test_non_csv_file_returns_400(self, client):
        """Request with non-CSV file should return 400."""
        data = {"file": (io.BytesIO(b"test"), "test.txt")}
        response = client.post(
            "/upload?file_type=device_inventory",
            data=data,
            content_type="multipart/form-data"
        )
        
        assert response.status_code == 400
        assert "File must be a CSV" in response.json["error"]

    def test_non_utf8_file_returns_400(self, client):
        """Request with non-UTF8 encoded file should return 400."""
        invalid_bytes = b"\xff\xfe"
        data = {"file": (io.BytesIO(invalid_bytes), "test.csv")}
        response = client.post(
            "/upload?file_type=device_inventory",
            data=data,
            content_type="multipart/form-data"
        )
        
        assert response.status_code == 400
        assert "UTF-8" in response.json["error"]

    def test_successful_upload(self, client, sample_csv_content, mocker):
        """Successful upload should return 201 with expected response."""
        mock_upload = mocker.patch("app.upload_to_s3")
        mock_upload.return_value = {
            "s3_key": "device_inventory/20231201120000_test.csv",
            "s3_url": "s3://test-bucket/device_inventory/20231201120000_test.csv"
        }
        
        data = {"file": (io.BytesIO(sample_csv_content), "test.csv")}
        response = client.post(
            "/upload?file_type=device_inventory",
            data=data,
            content_type="multipart/form-data"
        )
        
        assert response.status_code == 201
        assert response.json["message"] == "File uploaded successfully"
        assert response.json["bytes_processed"] == len(sample_csv_content)
        assert "s3_url" in response.json

    def test_s3_upload_failure_returns_500(self, client, sample_csv_content, mocker):
        """S3 upload failure should return 500."""
        mock_upload = mocker.patch("app.upload_to_s3")
        mock_upload.side_effect = Exception("Connection refused")
        
        data = {"file": (io.BytesIO(sample_csv_content), "test.csv")}
        response = client.post(
            "/upload?file_type=device_inventory",
            data=data,
            content_type="multipart/form-data"
        )
        
        assert response.status_code == 500
        assert "S3 upload failed" in response.json["error"]

    def test_validation_failure_returns_422(self, client, sample_csv_content, mocker):
        """Validation failure should return 422 with errors."""
        mock_validate = mocker.patch("app.validate_csv")
        mock_validate.return_value = [
            {"row": 2, "column": "email", "message": "Invalid email format"}
        ]
        
        data = {"file": (io.BytesIO(sample_csv_content), "test.csv")}
        response = client.post(
            "/upload?file_type=device_inventory",
            data=data,
            content_type="multipart/form-data"
        )
        
        assert response.status_code == 422
        assert response.json["error"] == "Validation failed"
        assert len(response.json["validation_errors"]) == 1
