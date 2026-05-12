import pandas as pd

df = pd.read_excel("data/TUL.xlsx")

print("\n✅ TUL Columns:")
for i, c in enumerate(df.columns):
    print(f"{i}: '{c}'")
