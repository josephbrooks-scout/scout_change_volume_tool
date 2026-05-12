import pandas as pd

xls = pd.ExcelFile("data/COP.xlsx")
print("\n✅ Sheets Found:")
for name in xls.sheet_names:
    print(f" - '{name}'")
