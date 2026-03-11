# =============================================================================
# training_model.py
# Car Price Prediction - Model Training Script
# =============================================================================
# This script loads the car dataset, preprocesses it, trains a Gradient
# Boosting Regressor (a powerful ensemble regression model from scikit-learn),
# evaluates accuracy, and saves the trained model as model.pkl
# =============================================================================

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import LabelEncoder

# ------------------------------------------------------------------
# STEP 1: Load Dataset
# ------------------------------------------------------------------
print("=" * 60)
print("  CAR PRICE PREDICTION - MODEL TRAINING")
print("=" * 60)

DATASET_PATH = os.path.join("datasets", "car_data.csv")

print(f"\n[1/6] Loading dataset from: {DATASET_PATH}")
df = pd.read_csv("E:\PYTHON  M L\car_price_prediction\datasets\car_data.csv")
print(f"      ✓ Dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"      Columns: {list(df.columns)}")

# ------------------------------------------------------------------
# STEP 2: Data Cleaning
# ------------------------------------------------------------------
print("\n[2/6] Cleaning data...")

# Drop duplicate rows
initial_rows = len(df)
df.drop_duplicates(inplace=True)
print(f"      ✓ Removed {initial_rows - len(df)} duplicate rows")

# Handle missing values
missing = df.isnull().sum()
if missing.sum() > 0:
    print(f"      Found missing values:\n{missing[missing > 0]}")
    # Fill numeric columns with median
    for col in df.select_dtypes(include=[np.number]).columns:
        df[col].fillna(df[col].median(), inplace=True)
    # Fill categorical columns with mode
    for col in df.select_dtypes(include=['object']).columns:
        df[col].fillna(df[col].mode()[0], inplace=True)
    print("      ✓ Missing values filled")
else:
    print("      ✓ No missing values found")

# Remove extreme outliers from price using IQR method
Q1 = df['price'].quantile(0.01)
Q3 = df['price'].quantile(0.99)
df = df[(df['price'] >= Q1) & (df['price'] <= Q3)]
print(f"      ✓ Outlier removal: {len(df)} rows remaining")

# STEP 3: Feature Engineering
print("\n[3/6] Engineering features...")

# Car age is more meaningful than raw year
df['car_age'] = 2024 - df['year']

# Kilometres per year gives usage intensity
df['km_per_year'] = df['km_driven'] / (df['car_age'] + 1)

print("      ✓ Added 'car_age' (2024 - year)")
print("      ✓ Added 'km_per_year' (km_driven / car_age)")

# STEP 4: Encode Categorical Variables
print("\n[4/6] Encoding categorical variables...")

CATEGORICAL_COLS = ['brand', 'model', 'fuel', 'transmission', 'owner', 'city']

# We store the encoders and their classes so app.py can replicate encoding
label_encoders = {}
encoder_classes = {}  # maps column → list of known classes

for col in CATEGORICAL_COLS:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    label_encoders[col] = le
    encoder_classes[col] = list(le.classes_)
    print(f"      ✓ Encoded '{col}': {len(le.classes_)} unique values")

# STEP 5: Feature Selection & Train/Test Split
print("\n[5/6] Splitting data into train/test sets...")

# Features used for prediction
FEATURE_COLS = ['brand', 'model', 'year', 'fuel', 'transmission',
                'km_driven', 'owner', 'city', 'car_age', 'km_per_year']

X = df[FEATURE_COLS]
y = np.log1p(df['price'])   # log-transform target for better regression fit

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)
print(f"      ✓ Training samples : {len(X_train)}")
print(f"      ✓ Testing  samples : {len(X_test)}")

# STEP 6: Train Model
print("\n[6/6] Training Gradient Boosting Regressor...")
print("      (This may take ~30 seconds for 100k rows...)")

model = GradientBoostingRegressor(
    n_estimators=200,
    learning_rate=0.1,
    max_depth=5,
    random_state=42,
    subsample=0.8
)
model.fit(X_train, y_train)
print("      ✓ Model training complete!")

# Evaluate Model
y_pred_log = model.predict(X_test)
y_pred = np.expm1(y_pred_log)     # reverse log-transform
y_actual = np.expm1(y_test)

r2  = r2_score(y_actual, y_pred)
mae = mean_absolute_error(y_actual, y_pred)

print("\n" + "=" * 60)
print("  MODEL EVALUATION RESULTS")
print("=" * 60)
print(f"  R² Score (Accuracy) : {r2:.4f}  ({r2*100:.2f}%)")
#print(f"  Mean Absolute Error : ₹{mae:,.0f}")

if r2 >= 0.90:
    print(f"\n  ✅ SUCCESS! R² > 0.90 — Target achieved!")
else:
    print(f"\n  ⚠️  R² below 0.90 — consider feature tuning")
print("=" * 60)

# Save Model + Encoders + Feature List
model_data = {
    "model"           : model,
    "encoder_classes" : encoder_classes,   # {col: [class1, class2, ...]}
    "feature_cols"    : FEATURE_COLS,
    "categorical_cols": CATEGORICAL_COLS,
}

with open("model.pkl", "wb") as f:
    pickle.dump(model_data, f)

print("\n  ✓ model.pkl saved successfully!")
print("  → Run  python app.py  to start the web application.")
print("=" * 60)
