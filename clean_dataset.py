
import pandas as pd

# Load the original dataset
data = pd.read_csv("dataset/Crop_recommendation.csv")

print("Original dataset shape:", data.shape)

# Remove duplicate records
data = data.drop_duplicates()

# Remove rows with missing values
data = data.dropna()

# Remove unnecessary spaces from crop labels
data["label"] = data["label"].str.strip().str.lower()

# Save the cleaned dataset
data.to_csv("dataset/cleaned_crop_data.csv", index=False)

print("\nDATA CLEANING COMPLETED!")
print("Cleaned dataset shape:", data.shape)

print("\nMissing values:")
print(data.isnull().sum())

print("\nDuplicate records:", data.duplicated().sum())

print("\nAvailable crops:")
print(sorted(data["label"].unique()))

print("\nCleaned dataset saved successfully!")
