# parse_ddl_to_schema.py
import re
import pandas as pd
import sys
import os

def parse_ddl_to_schema(ddl_file_path, output_excel_path="sbi_schema_for_upload.xlsx"):
    """
    Parses a single Oracle SQL DDL file containing multiple CREATE TABLE statements.
    Outputs an Excel file in TABLE ~ COLUMN ~ DATATYPE format, ready to upload to DataForge UI.
    """
    
    if not os.path.exists(ddl_file_path):
        print(f"ERROR: File not found: {ddl_file_path}")
        sys.exit(1)

    with open(ddl_file_path, 'r', errors='replace') as f:
        content = f.read()

    # ── Step 1: Strip comments ────────────────────────────────────────────
    content = re.sub(r'--[^\n]*', '', content)           # single-line comments
    content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)  # block comments

    # ── Step 2: Find all CREATE TABLE blocks ──────────────────────────────
    # Handles: CREATE TABLE name (...); and CREATE TABLE schema.name (...);
    table_pattern = re.compile(
        r'CREATE\s+TABLE\s+(?:\w+\.)?(\w+)\s*\((.*?)\)\s*;',
        re.IGNORECASE | re.DOTALL
    )

    # ── Step 3: Match valid column definitions inside each table ──────────
    # Matches lines like:  COL_NAME   VARCHAR2(100)  [NOT NULL] [DEFAULT ...]
    column_pattern = re.compile(
        r'^\s*(\w+)\s+'
        r'(VARCHAR2\s*\(\s*\d+\s*(?:BYTE|CHAR)?\s*\)'
        r'|NVARCHAR2\s*\(\s*\d+\s*\)'
        r'|VARCHAR\s*\(\s*\d+\s*\)'
        r'|CHAR\s*\(\s*\d+\s*\)'
        r'|NUMBER\s*(?:\(\s*\d+\s*(?:,\s*\d+)?\s*\))?'
        r'|INTEGER|INT|SMALLINT|FLOAT|BINARY_FLOAT|BINARY_DOUBLE'
        r'|DATE'
        r'|TIMESTAMP\s*(?:\(\s*\d+\s*\))?(?:\s+WITH\s+(?:LOCAL\s+)?TIME\s+ZONE)?'
        r'|CLOB|NCLOB|BLOB|RAW\s*\(\s*\d+\s*\)'
        r')',
        re.IGNORECASE | re.MULTILINE
    )

    # Keywords that are NOT column names (Oracle constraint clauses)
    RESERVED = {
        'CONSTRAINT', 'PRIMARY', 'FOREIGN', 'UNIQUE', 'CHECK',
        'ENABLE', 'DISABLE', 'VALIDATE', 'NOVALIDATE', 'RELY', 'NORELY'
    }

    schema_lines = []
    tables_found = []

    for table_match in table_pattern.finditer(content):
        table_name = table_match.group(1).upper()
        table_body = table_match.group(2)
        tables_found.append(table_name)
        col_count = 0

        for col_match in column_pattern.finditer(table_body):
            col_name = col_match.group(1).upper()
            datatype  = col_match.group(2).upper().strip()

            if col_name in RESERVED:
                continue

            # Normalize datatype — remove BYTE/CHAR qualifiers, collapse spaces
            datatype = re.sub(r'\s*(BYTE|CHAR)\s*', '', datatype)
            datatype = re.sub(r'\s+', '', datatype)

            schema_lines.append(f"{table_name} ~ {col_name} ~ {datatype}")
            col_count += 1

        print(f"  ✔  {table_name:<50} {col_count} columns")

    if not schema_lines:
        print("\nWARNING: No columns were parsed. Check that your DDL uses standard Oracle syntax.")
        sys.exit(1)

    # ── Step 4: Write to Excel ─────────────────────────────────────────────
    df = pd.DataFrame(schema_lines, columns=["Schema"])
    df.to_excel(output_excel_path, index=False, header=False)

    print(f"\n{'─'*60}")
    print(f"  Tables parsed : {len(tables_found)}")
    print(f"  Total columns : {len(schema_lines)}")
    print(f"  Output file   : {output_excel_path}")
    print(f"{'─'*60}")
    print(f"\n  Next step: Upload '{output_excel_path}' to the DataForge UI at http://localhost:8000")

    return output_excel_path


if __name__ == "__main__":
    # Usage: python parse_ddl_to_schema.py your_schema.sql
    # Or just drop your file name below:
    
    ddl_file = sys.argv[1] if len(sys.argv) > 1 else "schema.sql"
    parse_ddl_to_schema(ddl_file)
