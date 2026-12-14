import os
import joblib
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

from preprocess import load_data, clean_data, split_data, scale_data

# ---------- Load and prepare data (Steps 1-3) ----------
df = load_data()
df = clean_data(df)
X_train, X_test, y_train, y_test = split_data(df)

# KNN needs scaled data
X_train_scaled, X_test_scaled, scaler = scale_data(X_train, X_test)

# ---------- Train KNN and check its accuracy (Step 4) ----------
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(X_train_scaled, y_train)

train_acc = accuracy_score(y_train, knn.predict(X_train_scaled))
y_pred = knn.predict(X_test_scaled)
test_acc = accuracy_score(y_test, y_pred)

print("=" * 50)
print("KNN")
print("=" * 50)
print(f"Train accuracy: {train_acc * 100:.2f}%")
print(f"Test accuracy : {test_acc * 100:.2f}%")
print("\nConfusion matrix (rows = actual, columns = predicted):")
print(confusion_matrix(y_test, y_pred))
print("\nDetailed report:")
print(classification_report(y_test, y_pred, target_names=["Unfit", "Fit"]))

# ---------- Save the model, the scaler and the column order (Step 5) ----------
os.makedirs("saved_models", exist_ok=True)
joblib.dump(knn, "saved_models/knn_model.joblib")
joblib.dump(scaler, "saved_models/scaler.joblib")
joblib.dump(list(X_train.columns), "saved_models/feature_columns.joblib")

print("Saved to the 'saved_models' folder:")
print("  knn_model.joblib, scaler.joblib, feature_columns.joblib")