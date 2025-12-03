from validators.device_inventory import validate_device_inventory
from validators.network_config import validate_network_config
from validators.user_list import validate_user_list

VALIDATORS = {
    "device_inventory": validate_device_inventory,
    "network_config": validate_network_config,
    "user_list": validate_user_list
}


def validate_csv(file_type: str, csv_content: str) -> list[dict]:
    """
    Validate CSV content based on file type.
    
    Args:
        file_type: The type of CSV file being validated
        csv_content: The CSV content as a string
        
    Returns:
        List of validation errors. Empty list means validation passed.
        Each error is a dict with keys: row, column, message
    """
    validator = VALIDATORS.get(file_type)
    if not validator:
        return [{"row": None, "column": None, "message": f"Unknown file type: {file_type}"}]
    
    return validator(csv_content)

