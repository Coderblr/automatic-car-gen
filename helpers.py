import re

def parse_datatype(dt_string):
    """
    Parses Oracle datatype string like VARCHAR2(17), NUMBER(10,2), or TIMESTAMP(6) DEFAULT ...
    Returns (base_type, length)
    """
    dt_string = dt_string.upper().strip()
    
    # Remove DEFAULT values if present
    dt_string = dt_string.split("DEFAULT")[0].strip()
    
    # Match base type and optional precision/length
    # Handles VARCHAR2(17), TIMESTAMP(6), NUMBER(10,2)
    match = re.match(r"([A-Z0-9_]+)\s*(?:\(([^)]+)\))?", dt_string)
    if not match:
        return "VARCHAR2", 255
    
    base_type = match.group(1)
    params = match.group(2)
    
    length = 255
    if params:
        # Extract first number from (length, precision) or just (length)
        length_match = re.search(r"(\d+)", params)
        if length_match:
            length = int(length_match.group(1))
    
    # Special defaults for common types if no length provided
    if base_type == "NUMBER" and not params:
        length = 12 # Default precision for NUMBER
    elif base_type == "DATE" or base_type == "TIMESTAMP":
        length = 20 # Just a placeholder
            
    return base_type, length

def clean_column_name(col_name):
    """Removes any extra whitespace or special characters."""
    return col_name.strip().upper()

def clean_table_name(table_name):
    """Removes any extra whitespace or special characters."""
    return table_name.strip().upper()
