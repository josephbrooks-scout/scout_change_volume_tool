import pandas as pd

file_path = "data/COP.xlsx"

xls = pd.ExcelFile(file_path)
print("\n📌 Sheet Names in COP.xlsx:")
print(xls.sheet_names)
