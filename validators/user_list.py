def validate_user_list(csv_content: str) -> list[dict]:
    """
    Validate user list CSV content.
    
    Args:
        csv_content: The CSV content as a string
        
    Returns:
        List of validation errors. Empty list means validation passed.
        Each error is a dict with keys: row, column, message
    """
    # TODO: Implement validation logic
    # Example error format:
    # return [{"row": 2, "column": "email", "message": "Invalid email format"}]
    return []

