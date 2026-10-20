
import pandas as pd

df = pd.read_csv("data/products.csv")

print("Dataset loaded successfully!")
print("Number of products:", len(df))
print("\nColumns:")
print(df.columns.tolist())
print("\nFirst five products:")
print(df.head())
