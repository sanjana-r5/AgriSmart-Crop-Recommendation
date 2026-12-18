
import pandas as pd

# Load cleaned dataset
data = pd.read_csv("dataset/cleaned_crop_data.csv")

# Our 11 selected crops
target_crops = [
    "rice",
    "maize",
    "ragi",
    "groundnut",
    "arecanut",
    "coffee",
    "cotton",
    "wheat",
    "sugarcane",
    "soybean",
    "coconut"
]

# Find available crops
available = [
    crop for crop in target_crops
    if crop in data["label"].unique()
]

# Find missing crops
missing = [
    crop for crop in target_crops
    if crop not in data["label"].unique()
]

# Keep only available target crops
selected_data = data[data["label"].isin(available)]

# Save separately
selected_data.to_csv(
    "dataset/available_target_crops.csv",
    index=False
)

print("CROP PREPARATION COMPLETED!")

print("\nAvailable target crops:")
print(available)

print("\nMissing target crops:")
print(missing)

print("\nRecords for available crops:")
print(selected_data["label"].value_counts())

print("\nTotal selected records:", len(selected_data))
