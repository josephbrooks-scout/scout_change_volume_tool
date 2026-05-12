import pandas as pd

df = pd.read_excel("data/COP.xlsx", sheet_name=0, header=None)
print("Shape:", df.shape)
print(df.head(15))
print(df.iloc[:15, :20])  # show first 20 columns
