import pandas as pd

# Show all columns when printing
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# Load the dataset
df = pd.read_csv("fitness_classification_2000.csv")

print("Shape (rows, columns):", df.shape)

print("\nFirst 5 rows:")
print(df.head())

print("\nData types:")
print(df.dtypes)

print("\nMissing values per column:")
print(df.isnull().sum())

print("\nValues in 'Gender':")
print(df["Gender"].value_counts())

print("\nValues in 'Smoker':")
print(df["Smoker"].value_counts())

print("\nValues in 'Fitness_Status' (our target):")
print(df["Fitness_Status"].value_counts())

print("\nNumeric summary:")
print(df.describe())

print("\nDuplicate rows:", df.duplicated().sum())