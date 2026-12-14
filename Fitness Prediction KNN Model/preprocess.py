import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

CSV_FILE = "fitness_classification_2000.csv"


def load_data(path=CSV_FILE):
    """Load the dataset from the CSV file."""
    return pd.read_csv(path)


def clean_data(df):
    """Step 2: drop Person_ID and convert the 3 text columns to numbers."""
    df = df.copy()

    # Person_ID is only a label for each row, it does not help prediction
    df = df.drop(columns=["Person_ID"])

    # Gender: Male -> 1, Female -> 0
    df["Gender"] = df["Gender"].map({"Male": 1, "Female": 0})

    # Smoker: Yes -> 1, No -> 0
    df["Smoker"] = df["Smoker"].map({"Yes": 1, "No": 0})

    # Fitness_Status (our target): Fit -> 1, Unfit -> 0
    df["Fitness_Status"] = df["Fitness_Status"].map({"Fit": 1, "Unfit": 0})

    return df


def split_data(df):
    """Step 3a: split into inputs (X) and answer (y), then into train and test parts."""
    X = df.drop(columns=["Fitness_Status"])   # the 14 input columns
    y = df["Fitness_Status"]                  # the answer: 1 = Fit, 0 = Unfit

    # 80% train / 20% test. stratify keeps the Fit / Unfit ratio equal in both parts.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    return X_train, X_test, y_train, y_test


def scale_data(X_train, X_test):
    """Step 3b: scale all columns to the same scale (mean 0, spread 1). Needed for KNN.
    The scaler learns from the TRAIN part only, then is applied to both parts."""
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    return X_train_scaled, X_test_scaled, scaler


if __name__ == "__main__":
    # Quick test: run this file directly (python preprocess.py)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)

    df = load_data()
    df = clean_data(df)
    X_train, X_test, y_train, y_test = split_data(df)

    print("Train size:", X_train.shape, " Test size:", X_test.shape)
    print("Fit ratio in train:", round(y_train.mean(), 3), " in test:", round(y_test.mean(), 3))
    print("Columns used for prediction:", list(X_train.columns))

    X_train_scaled, X_test_scaled, scaler = scale_data(X_train, X_test)
    scaled_df = pd.DataFrame(X_train_scaled, columns=X_train.columns)
    print("\nAfter scaling (train): mean should be ~0, std ~1")
    print(scaled_df.describe().loc[["mean", "std"]].round(2))