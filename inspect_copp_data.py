import pandas as pd

file_path = "data/COP.xlsx"
sheet = "COPP - Lifecycle Average"

# Load first 50 rows (no headers)
df = pd.read_excel(file_path, sheet_name=sheet, header=None)

print("\n🔍 Preview of COPP sheet (first 50 rows):")
print(df.head(50).to_string())

