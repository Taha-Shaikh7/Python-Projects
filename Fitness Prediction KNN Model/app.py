import os
import joblib
import pandas as pd
import streamlit as st

# ---------- Page settings ----------
st.set_page_config(page_title="Fitness Predictor", page_icon="💪", layout="centered")

# ---------- Allowed range of each value (taken from the training dataset) ----------
RANGES = {
    "Age": (18, 65),
    "Height_cm": (142.4, 195.5),
    "Weight_kg": (40.3, 141.6),
    "BMI": (19.0, 38.0),
    "Resting_Heart_Rate_bpm": (48, 108),
    "Systolic_BP": (98, 165),
    "Diastolic_BP": (60, 105),
    "Daily_Steps": (1000, 16685),
    "Weekly_Workout_Minutes": (0, 417),
    "Sleep_Hours": (4.0, 9.0),
    "VO2_Max": (18.0, 59.4),
    "Body_Fat_Percentage": (8.0, 48.0),
}

# ---------- Load the saved model files (made by train_models.py) ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "saved_models")


@st.cache_resource
def load_files():
    model = joblib.load(os.path.join(MODEL_DIR, "knn_model.joblib"))
    scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.joblib"))
    columns = joblib.load(os.path.join(MODEL_DIR, "feature_columns.joblib"))
    return model, scaler, columns


if not os.path.exists(os.path.join(MODEL_DIR, "knn_model.joblib")):
    st.error("Saved model not found. Please run 'python train_models.py' first.")
    st.stop()

model, scaler, columns = load_files()

# ---------- Title ----------
st.title("💪 Fitness Predictor")
st.write("Enter your health information. The AI model (KNN) will predict whether you are **Fit** or **Not Fit**.")
st.caption("Each box only accepts values in the range the model was trained on.")

# ---------- Input form ----------
st.subheader("Personal information")
c1, c2 = st.columns(2)
age = c1.number_input("Age (years)", min_value=RANGES["Age"][0], max_value=RANGES["Age"][1], value=41, step=1)
gender = c2.selectbox("Gender", ["Male", "Female"])
height = c1.number_input("Height (cm)", min_value=RANGES["Height_cm"][0], max_value=RANGES["Height_cm"][1], value=168.9, step=0.1, format="%.1f")
weight = c2.number_input("Weight (kg)", min_value=RANGES["Weight_kg"][0], max_value=RANGES["Weight_kg"][1], value=73.7, step=0.1, format="%.1f")
smoker = c1.selectbox("Do you smoke?", ["No", "Yes"])

# BMI is calculated automatically from height and weight
bmi = round(weight / (height / 100) ** 2, 1)
c2.metric("BMI (calculated)", bmi)
if bmi < RANGES["BMI"][0] or bmi > RANGES["BMI"][1]:
    st.warning("Your BMI is outside the range the model was trained on (19 to 38), so the result may be less reliable.")

st.subheader("Heart and blood pressure")
c1, c2, c3 = st.columns(3)
heart_rate = c1.number_input("Resting heart rate (bpm)", min_value=RANGES["Resting_Heart_Rate_bpm"][0], max_value=RANGES["Resting_Heart_Rate_bpm"][1], value=72, step=1)
systolic = c2.number_input("Systolic BP (mmHg)", min_value=RANGES["Systolic_BP"][0], max_value=RANGES["Systolic_BP"][1], value=122, step=1)
diastolic = c3.number_input("Diastolic BP (mmHg)", min_value=RANGES["Diastolic_BP"][0], max_value=RANGES["Diastolic_BP"][1], value=79, step=1)

st.subheader("Lifestyle")
c1, c2, c3 = st.columns(3)
steps = c1.number_input("Daily steps", min_value=RANGES["Daily_Steps"][0], max_value=RANGES["Daily_Steps"][1], value=7150, step=100)
workout = c2.number_input("Workout minutes per week", min_value=RANGES["Weekly_Workout_Minutes"][0], max_value=RANGES["Weekly_Workout_Minutes"][1], value=142, step=5)
sleep = c3.number_input("Sleep hours per day", min_value=RANGES["Sleep_Hours"][0], max_value=RANGES["Sleep_Hours"][1], value=7.0, step=0.1, format="%.1f")

st.subheader("Body measurements")
c1, c2 = st.columns(2)
vo2 = c1.number_input("VO2 max", min_value=RANGES["VO2_Max"][0], max_value=RANGES["VO2_Max"][1], value=35.0, step=0.1, format="%.1f")
body_fat = c2.number_input("Body fat (%)", min_value=RANGES["Body_Fat_Percentage"][0], max_value=RANGES["Body_Fat_Percentage"][1], value=24.6, step=0.1, format="%.1f")

# ---------- Predict ----------
if st.button("Predict", type="primary", use_container_width=True):
    person = {
        "Age": age,
        "Gender": 1 if gender == "Male" else 0,
        "Height_cm": height,
        "Weight_kg": weight,
        "BMI": bmi,
        "Resting_Heart_Rate_bpm": heart_rate,
        "Systolic_BP": systolic,
        "Diastolic_BP": diastolic,
        "Daily_Steps": steps,
        "Weekly_Workout_Minutes": workout,
        "Sleep_Hours": sleep,
        "VO2_Max": vo2,
        "Body_Fat_Percentage": body_fat,
        "Smoker": 1 if smoker == "Yes" else 0,
    }

    # Safety check: stop if any value is outside the range the model was trained on
    # (BMI is only a warning above, because it is calculated from height and weight)
    for column, (low, high) in RANGES.items():
        if column != "BMI" and not (low <= person[column] <= high):
            st.error(f"{column} must be between {low} and {high}. Please correct it.")
            st.stop()

    # Same order as training, then scale, then predict
    x = pd.DataFrame([person])[columns]
    x_scaled = scaler.transform(x)
    probabilities = model.predict_proba(x_scaled)[0]   # [P(Unfit), P(Fit)]
    is_fit = probabilities[1] > 0.5
    confidence = max(probabilities) * 100

    st.divider()
    if is_fit:
        st.success(f"## Result: FIT\nModel confidence: {confidence:.0f}%")
    else:
        st.error(f"## Result: NOT FIT\nModel confidence: {confidence:.0f}%")

    st.caption("This is an educational estimate from a machine learning model. It is not a medical diagnosis.")