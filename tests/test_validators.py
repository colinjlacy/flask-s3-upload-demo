import pytest


class TestValidators:
    """Tests for CSV validators."""

    def test_validate_csv_unknown_file_type(self):
        """Unknown file type should return error."""
        from validators import validate_csv
        
        errors = validate_csv("unknown_type", "test,data")
        
        assert len(errors) == 1
        assert "Unknown file type" in errors[0]["message"]

    def test_validate_csv_device_inventory_returns_empty(self):
        """Device inventory validator should return empty list (stubbed)."""
        from validators import validate_csv
        
        errors = validate_csv("device_inventory", "col1,col2\nval1,val2")
        
        assert errors == []

    def test_validate_csv_network_config_returns_empty(self):
        """Network config validator should return empty list (stubbed)."""
        from validators import validate_csv
        
        errors = validate_csv("network_config", "col1,col2\nval1,val2")
        
        assert errors == []

    def test_validate_csv_user_list_returns_empty(self):
        """User list validator should return empty list (stubbed)."""
        from validators import validate_csv
        
        errors = validate_csv("user_list", "col1,col2\nval1,val2")
        
        assert errors == []

    def test_validators_registry_contains_all_types(self):
        """Validators registry should contain all file types."""
        from validators import VALIDATORS
        from config import FILE_TYPES
        
        for file_type in FILE_TYPES:
            assert file_type in VALIDATORS

