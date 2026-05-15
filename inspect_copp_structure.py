"""
Diagnostic script to understand the actual COPP file structure
"""
import pandas as pd
import sys

# Try to read the COPP file
try:
    file_path = "COPP 2.3_CLEAN BF Milestone_Sept 25 2025.xlsx"
    xl = pd.ExcelFile(file_path)
    
    print("Sheet names:", xl.sheet_names)
    print("\n" + "="*80)
    
    # Try the most likely sheet
    sheet_name = "SCOUT COPP v3.1 CLEAN" if "SCOUT COPP v3.1 CLEAN" in xl.sheet_names else xl.sheet_names[0]
    print(f"\nReading sheet: {sheet_name}\n")
    
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
    
    print(f"Shape: {df.shape} (rows x cols)")
    print("\nFirst 100 rows, first 30 columns:")
    print(df.iloc[:100, :30].to_string())
    
    print("\n" + "="*80)
    print("\nLooking for trim row (with percentages like 29.62%, 58.14%, 12.24%):")
    
    for i in range(min(50, len(df))):
        row_text = " | ".join(str(v).strip() for v in df.iloc[i].tolist()[:20])
        if "%" in row_text or any(x in str(df.iloc[i, 0]).lower() for x in ["trim", "traveler", "terra", "base", "mid", "high"]):
            print(f"Row {i}: {row_text}")
    
    print("\n" + "="*80)
    print("\nLooking for PR code rows (3-letter codes like K8G, QQ9, 2JB, 2JC, etc.):")
    
    for i in range(min(100, len(df))):
        first_val = str(df.iat[i, 0]).strip().upper()
        # Check if it looks like a PR code (3 alphanumeric chars)
        if len(first_val) == 3 and first_val.isalnum() and any(c.isalpha() for c in first_val):
            row_text = " | ".join(str(v).strip() for v in df.iloc[i].tolist()[:25])
            print(f"Row {i}: {row_text}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
