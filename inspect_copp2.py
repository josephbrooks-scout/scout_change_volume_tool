import pandas as pd

path = "data/76399456-f3c2-432d-9fe9-08d2f377c991.xlsx"

# List sheet names
xls = pd.ExcelFile(path)
print("SHEETS:", xls.sheet_names)

# Preview first sheet
df = pd.read_excel(path, sheet_name=0, header=None)
print("\nFIRST SHEET PREVIEW:")
print(df.iloc[:15, :20])  # rows x columns sample

# If more than one sheet, preview the second too
if len(xls.sheet_names) > 1:
    df2 = pd.read_excel(path, sheet_name=1, header=None)
    print("\nSECOND SHEET PREVIEW:")
    print(df2.iloc[:15, :20])
