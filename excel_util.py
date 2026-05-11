import pandas as pd
import os
from utils.helpers import parse_datatype, clean_column_name, clean_table_name

def read_schema_excel(file_path):
    """
    Reads the schema from Excel.
    Expected format: TABLE_NAME ~ COLUMN_NAME ~ DATATYPE
    Returns a dictionary: { table_name: [ {col: ..., type: ..., length: ...}, ... ] }
    """
    # Read the first sheet
    df = pd.read_excel(file_path)
    
    # Often the columns are not named, or it's a single column with ~
    # We'll assume the user might have columns or a single line.
    # The requirement says: TABLE_NAME ~ COLUMN_NAME ~ DATATYPE
    
    schema_data = {}
    
    for index, row in df.iterrows():
        # Combine all values in row and split by '~' if it's not already split
        row_str = " ~ ".join([str(val) for val in row.values if pd.notna(val)])
        parts = [p.strip() for p in row_str.split("~")]
        
        if len(parts) >= 3:
            t_name = clean_table_name(parts[0])
            c_name = clean_column_name(parts[1])
            dt_raw = parts[2]
            
            base_type, length = parse_datatype(dt_raw)
            
            if t_name not in schema_data:
                schema_data[t_name] = []
                
            schema_data[t_name].append({
                "column": c_name,
                "base_type": base_type,
                "length": length,
                "raw_type": dt_raw
            })
            
    return schema_data

def write_data_to_excel(data_dict, output_path):
    """
    Writes multiple dataframes to an Excel file with multiple sheets.
    data_dict: { table_name: pd.DataFrame }
    """
    with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
        for table_name, df in data_dict.items():
            # Sheet name limit is 31 chars
            sheet_name = table_name[:31]
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Auto-column width
            worksheet = writer.sheets[sheet_name]
            for i, col in enumerate(df.columns):
                column_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                worksheet.set_column(i, i, column_len)
                
    return output_path
