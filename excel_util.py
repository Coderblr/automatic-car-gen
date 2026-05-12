import pandas as pd
import os
from utils.helpers import parse_datatype, clean_column_name, clean_table_name

def read_schema_excel(file_path):
    """
    Reads the schema from Excel.
    Supports two formats:
      Format A (single column): "TABLE_NAME ~ COLUMN_NAME ~ DATATYPE"
      Format B (three columns):  TABLE_NAME | COLUMN_NAME | DATATYPE
    """
    schema_data = {}

    # Read without assuming headers
    df = pd.read_excel(file_path, header=None)

    for index, row in df.iterrows():
        # Drop NaN cells from this row
        clean_cells = [str(val).strip() for val in row.values if pd.notna(val) and str(val).strip() != '']

        if not clean_cells:
            continue  # skip blank rows

        # ── Format A: single cell contains the full "A ~ B ~ C" string ──
        if len(clean_cells) == 1:
            parts = [p.strip() for p in clean_cells[0].split("~")]

        # ── Format B: three separate cells ───────────────────────────────
        elif len(clean_cells) >= 3:
            # Join first cell only if it accidentally contains a tilde
            if "~" in clean_cells[0]:
                parts = [p.strip() for p in clean_cells[0].split("~")]
            else:
                parts = clean_cells[:3]

        else:
            continue  # not enough data in this row

        if len(parts) < 3:
            print(f"  SKIP row {index}: not enough parts → {parts}")
            continue

        t_name = clean_table_name(parts[0])
        c_name = clean_column_name(parts[1])
        dt_raw = parts[2]

        # Guard: skip clearly wrong values
        if not t_name or not c_name or not dt_raw:
            continue
        if t_name.upper() in ("NAN", "NONE", "TABLE_NAME"):
            continue

        base_type, length = parse_datatype(dt_raw)

        if t_name not in schema_data:
            schema_data[t_name] = []

        schema_data[t_name].append({
            "column": c_name,
            "base_type": base_type,
            "length": length,
            "raw_type": dt_raw
        })

    # ── Debug summary ─────────────────────────────────────────────────────
    print("\nSchema read summary:")
    for tname, cols in schema_data.items():
        print(f"  {tname}: {len(cols)} columns → {[c['column'] for c in cols]}")

    return schema_data


def write_data_to_excel(data_dict, output_path):
    """
    Writes multiple dataframes to an Excel file with multiple sheets.
    """
    with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
        for table_name, df in data_dict.items():
            sheet_name = table_name[:31]
            df.to_excel(writer, sheet_name=sheet_name, index=False)

            worksheet = writer.sheets[sheet_name]
            for i, col in enumerate(df.columns):
                column_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                worksheet.set_column(i, i, min(column_len, 50))  # cap at 50 chars wide

    return output_path
