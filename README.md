# 🚗 AutoValuator — Car Price Prediction

A complete Machine Learning project that predicts the resale price of used cars in India, deployed as a modern Flask web application.

- **Model:** Gradient Boosting Regressor (scikit-learn)
- **Accuracy:** R² = 0.9680 (96.80%)
- **Dataset:** 100,000 Indian used car listings
- **Stack:** Python · Scikit-learn · Flask · HTML/CSS/JS

---

## 📁 Project Structure

```
car_price_prediction/
│
├── app.py                  ← Flask web application
├── training_model.py       ← Model training script
├── model.pkl               ← Saved trained model (auto-generated)
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
│
├── datasets/
│   └── car_data.csv        ← Training dataset (place here)
│
├── templates/
│   └── index.html          ← Frontend HTML (Jinja2 template)
│
└── static/
    ├── css/
    │   └── style.css       ← Styles
    └── js/
        └── script.js       ← Frontend JS (validation + AJAX)
```

---

## ⚙️ Setup & Installation

### 1. Clone / Download the project

```bash
cd car_price_prediction
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🧠 Train the Model

Run this **once** before starting the web app.

```bash
python training_model.py
```

**What it does:**
- Loads `datasets/car_data.csv`
- Cleans data & removes duplicates/outliers
- Engineers features (`car_age`, `km_per_year`)
- Encodes categorical columns
- Trains a Gradient Boosting Regressor
- Prints R² accuracy score
- Saves `model.pkl`

**Expected output:**
```
R² Score (Accuracy) : 0.9680  (96.80%)
✅ SUCCESS! R² > 0.90 — Target achieved!
✓ model.pkl saved successfully!
```

---

## 🌐 Run the Flask App

```bash
python app.py
```

Then open your browser at:

```
http://127.0.0.1:5000
```

---

## 🔮 How to Use

1. **Step 1 – Car Details:** Select brand, model, year, fuel type, and transmission
2. **Step 2 – Usage Info:** Set km driven with slider, pick owner history and city
3. **Click "Predict Price"** → See the estimated resale value instantly

---

## 📊 Model Details

| Feature          | Value                   |
|------------------|-------------------------|
| Algorithm        | Gradient Boosting Regressor |
| n_estimators     | 200                     |
| learning_rate    | 0.1                     |
| max_depth        | 5                       |
| Target transform | log1p / expm1           |
| Train/Test split | 80% / 20%               |
| R² Score         | 0.9680                  |
| MAE              | ₹30,800                 |

**Input Features:**
- Brand, Model, Year, Fuel Type, Transmission
- Kilometres Driven, Owner History, City
- Engineered: car_age, km_per_year

---

## 🚀 Deploy to Render

1. Push project to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt && python training_model.py`
   - **Start Command:** `gunicorn app:app`
5. Deploy!

---

## 🛑 Common Issues

| Problem | Solution |
|---------|----------|
| `model.pkl not found` | Run `python training_model.py` first |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| Port already in use | Change port: `python app.py` → edit `PORT=5001` |
| Low accuracy | Ensure dataset is in `datasets/car_data.csv` |

---

## 📄 License

MIT — Free to use and modify.
