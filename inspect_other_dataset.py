
import pandas as pd

data = pd.read_csv("dataset/other_crop_dataset.csv")

# Clean text columns
data["crop"] = data["crop"].str.strip().str.lower()
data["state"] = data["state"].str.strip()

# Select Karnataka records
karnataka_data = data[
    data["state"].str.lower() == "karnataka"
]

print("TOTAL KARNATAKA RECORDS:")
print(len(karnataka_data))

print("\nKARNATAKA CROP COUNTS:")
print(karnataka_data["crop"].value_counts())

print("\nKARNATAKA DATA PREVIEW:")
print(karnataka_data.head(10).to_string(index=False))

print("\nKARNATAKA DATASET SHAPE:")
print(karnataka_data.shape)
