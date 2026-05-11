import pandas as pd
import os

def create_sample_schema():
    data = [
        "SBI_AGRILMS_ACCOUNT_DETAILS_STG ~ ACCOUNTID ~ VARCHAR2(17)",
        "SBI_AGRILMS_ACCOUNT_DETAILS_STG ~ CIF ~ VARCHAR2(22)",
        "SBI_AGRILMS_ACCOUNT_DETAILS_STG ~ USERNAME ~ VARCHAR2(50)",
        "SBI_AGRILMS_ACCOUNT_DETAILS_STG ~ REMARKS ~ VARCHAR2(255)",
        "SBI_AGRILMS_ACCOUNT_DETAILS_STG ~ IUD_INDICATOR ~ VARCHAR2(1)",
        "SBI_AGRILMS_SECURITY_INFO_STG ~ ACCOUNTID ~ VARCHAR2(17)",
        "SBI_AGRILMS_SECURITY_INFO_STG ~ COLLATERAL_NUMBER ~ VARCHAR2(20)",
        "SBI_AGRILMS_SECURITY_INFO_STG ~ VALUER_NAME ~ VARCHAR2(100)",
        "SBI_AGRILMS_SECURITY_INFO_STG ~ DECISION_TEXT ~ VARCHAR2(500)"
    ]
    
    df = pd.DataFrame(data, columns=["Schema"])
    output_path = "sample_schema.xlsx"
    df.to_excel(output_path, index=False, header=False)
    print(f"Sample schema created at: {output_path}")

if __name__ == "__main__":
    create_sample_schema()
