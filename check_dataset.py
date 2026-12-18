import pandas as pd

file_path = "dataset/Crop_recommendation.csv"

data = pd.read_csv(file_path)

print("DATASET LOADED SUCCESSFULLY!")

print("\nFirst 5 records:")
print(data.head())

print("\nColumn names:")
print(data.columns.tolist())

print("\nDataset shape:")
print(data.shape)

print("\nCrop names:")
print(data["label"].unique())

print("\nCrop counts:")
print(data["label"].value_counts())