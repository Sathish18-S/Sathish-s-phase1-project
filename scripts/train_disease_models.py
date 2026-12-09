import os
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from sklearn.impute import SimpleImputer
from sklearn.calibration import CalibratedClassifierCV
import joblib

ARTIFACTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "ml_artifacts"))
DATASETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "datasets"))
REAL_DATASETS_DIR = os.path.join(DATASETS_DIR, "real")
os.makedirs(ARTIFACTS_DIR, exist_ok=True)
os.makedirs(DATASETS_DIR, exist_ok=True)
os.makedirs(REAL_DATASETS_DIR, exist_ok=True)

np.random.seed(42)

def load_real_or_synthetic(dataset_name: str, schema: dict):
    """
    Load real dataset from datasets/real/ if available, otherwise generate synthetic data.
    schema defines: target_col, feature_cols, missing_values_marker
    """
    real_path = os.path.join(REAL_DATASETS_DIR, f"{dataset_name}.csv")
    if os.path.exists(real_path):
        print(f"[+] Loading REAL dataset: {real_path}")
        df = pd.read_csv(real_path)
        # Handle missing values if specified
        if schema.get("missing_values_marker"):
            df.replace(schema["missing_values_marker"], np.nan, inplace=True)
        return df
    else:
        print(f"[!] Real dataset not found at {real_path}, generating synthetic fallback...")
        return None

def train_model_with_cv(X_train, y_train, X_test, y_test, features, model_name, dataset_desc, use_class_weight=False):
    """Train model with 5-fold Stratified CV, calibration, and full metrics."""
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # 5-fold Stratified Cross-Validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    base_model = RandomForestClassifier(
        n_estimators=200, max_depth=8, random_state=42,
        class_weight="balanced" if use_class_weight else None
    )
    cv_scores = cross_val_score(base_model, X_train_scaled, y_train, cv=cv, scoring='roc_auc', n_jobs=-1)
    cv_roc_auc_mean = float(np.mean(cv_scores))
    
    # Train on full training set with calibration
    calibrated_model = CalibratedClassifierCV(base_model, method='isotonic', cv=3)
    calibrated_model.fit(X_train_scaled, y_train)
    
    preds = calibrated_model.predict(X_test_scaled)
    probs = calibrated_model.predict_proba(X_test_scaled)[:, 1]
    
    # Feature importances from base estimator
    feature_importances = dict(zip(features, [round(float(v), 4) for v in base_model.fit(X_train_scaled, y_train).feature_importances_]))
    
    metrics = {
        "model_name": model_name,
        "version": "v2.0.0",
        "dataset": dataset_desc,
        "features": features,
        "feature_importances": feature_importances,
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "precision": round(float(precision_score(y_test, preds)), 4),
        "recall": round(float(recall_score(y_test, preds)), 4),
        "f1_score": round(float(f1_score(y_test, preds)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, probs)), 4),
        "cv_roc_auc_mean": round(cv_roc_auc_mean, 4),
        "confusion_matrix": confusion_matrix(y_test, preds).tolist()
    }
    
    return calibrated_model, scaler, metrics


def generate_and_train_diabetes():
    """Trains Diabetes Risk Classifier - PIMA Indians Diabetes (7 features + outcome)."""
    schema = {
        "target_col": "Outcome",
        "feature_cols": ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age'],
        "missing_values_marker": 0  # In PIMA, 0 in Glucose, BP, SkinThickness, Insulin, BMI means missing
    }
    
    df = load_real_or_synthetic("diabetes", schema)
    
    if df is None:
        # Synthetic fallback
        n_samples = 1200
        glucose = np.random.normal(120, 32, n_samples).clip(60, 260)
        bp = np.random.normal(72, 14, n_samples).clip(45, 130)
        skin = np.random.normal(25, 10, n_samples).clip(5, 70)
        insulin = np.random.normal(110, 80, n_samples).clip(15, 450)
        bmi = np.random.normal(32, 7, n_samples).clip(16, 60)
        dpf = np.random.exponential(0.4, n_samples).clip(0.05, 2.5)
        age = np.random.uniform(21, 75, n_samples)
        pregnancies = np.random.poisson(3, n_samples).clip(0, 17)
        
        logit = (
            0.035 * (glucose - 100) +
            0.02 * (bmi - 25) +
            0.025 * (age - 35) +
            0.8 * dpf +
            0.01 * (bp - 80) - 1.8
        )
        prob = 1 / (1 + np.exp(-logit))
        y = (prob > 0.45).astype(int)
        
        features = schema["feature_cols"]
        X = pd.DataFrame({
            'Pregnancies': pregnancies, 'Glucose': glucose, 'BloodPressure': bp,
            'SkinThickness': skin, 'Insulin': insulin, 'BMI': bmi,
            'DiabetesPedigreeFunction': dpf, 'Age': age
        })
        csv_path = os.path.join(DATASETS_DIR, "diabetes_dataset.csv")
        df_save = X.copy()
        df_save['Outcome'] = y
        df_save.to_csv(csv_path, index=False)
        dataset_desc = "Pima Diabetes Benchmark Standard - Synthetic Fallback (n=1200)"
    else:
        # Real dataset loaded
        # Handle missing values (0 in certain columns)
        for col in ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']:
            if col in df.columns:
                df[col] = df[col].replace(0, np.nan)
        
        imputer = SimpleImputer(strategy='median')
        feature_cols = [c for c in schema["feature_cols"] if c in df.columns]
        X = pd.DataFrame(imputer.fit_transform(df[feature_cols]), columns=feature_cols)
        y = df[schema["target_col"]].astype(int)
        
        csv_path = os.path.join(DATASETS_DIR, "diabetes_dataset.csv")
        df.to_csv(csv_path, index=False)
        dataset_desc = f"PIMA Indians Diabetes - Real Dataset (n={len(df)})"
        features = feature_cols
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    model, scaler, metrics = train_model_with_cv(
        X_train, y_train, X_test, y_test, features,
        "Diabetes Risk Predictor", dataset_desc
    )
    
    joblib.dump(model, os.path.join(ARTIFACTS_DIR, "diabetes_model.joblib"))
    joblib.dump(scaler, os.path.join(ARTIFACTS_DIR, "diabetes_scaler.joblib"))
    with open(os.path.join(ARTIFACTS_DIR, "diabetes_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"[+] Trained Diabetes Model: Accuracy={metrics['accuracy']}, AUC={metrics['roc_auc']}, CV_AUC={metrics['cv_roc_auc_mean']}")
    return metrics

def generate_and_train_heart():
    """Trains Heart Disease Classifier - Cleveland Heart Disease (11 features + target)."""
    schema = {
        "target_col": "target",
        "feature_cols": ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal'],
        "missing_values_marker": None
    }
    
    df = load_real_or_synthetic("heart", schema)
    
    if df is None:
        # Synthetic fallback
        n_samples = 1200
        age = np.random.uniform(29, 78, n_samples)
        sex = np.random.choice([0, 1], n_samples, p=[0.35, 0.65])
        chest_pain_type = np.random.choice([0, 1, 2, 3], n_samples, p=[0.48, 0.17, 0.28, 0.07])
        resting_bp = np.random.normal(132, 18, n_samples).clip(90, 200)
        cholesterol = np.random.normal(246, 50, n_samples).clip(120, 500)
        fasting_bs = np.random.choice([0, 1], n_samples, p=[0.85, 0.15])
        resting_ecg = np.random.choice([0, 1, 2], n_samples)
        max_hr = np.random.normal(149, 23, n_samples).clip(70, 210)
        exercise_angina = np.random.choice([0, 1], n_samples, p=[0.67, 0.33])
        oldpeak = np.random.exponential(1.0, n_samples).clip(0, 6.0)
        st_slope = np.random.choice([0, 1, 2], n_samples, p=[0.1, 0.45, 0.45])
        ca = np.random.choice([0, 1, 2, 3], n_samples, p=[0.6, 0.2, 0.1, 0.1])
        thal = np.random.choice([0, 1, 2, 3], n_samples, p=[0.02, 0.55, 0.2, 0.23])
        
        logit = (
            0.03 * (age - 50) +
            0.6 * sex +
            0.5 * chest_pain_type +
            0.015 * (resting_bp - 120) +
            0.005 * (cholesterol - 200) -
            0.02 * (max_hr - 150) +
            1.1 * exercise_angina +
            0.6 * oldpeak - 1.2
        )
        prob = 1 / (1 + np.exp(-logit))
        y = (prob > 0.5).astype(int)
        
        features = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope']
        X = pd.DataFrame({
            'age': age, 'sex': sex, 'cp': chest_pain_type,
            'trestbps': resting_bp, 'chol': cholesterol, 'fbs': fasting_bs,
            'restecg': resting_ecg, 'thalach': max_hr, 'exang': exercise_angina,
            'oldpeak': oldpeak, 'slope': st_slope
        })
        csv_path = os.path.join(DATASETS_DIR, "heart_disease_dataset.csv")
        df_save = X.copy()
        df_save['target'] = y
        df_save.to_csv(csv_path, index=False)
        dataset_desc = "Cleveland Heart Disease Standard - Synthetic Fallback (n=1200)"
    else:
        # Real dataset loaded
        # Map column names if needed
        col_map = {'cp': 'chest_pain_type', 'trestbps': 'resting_bp', 'chol': 'cholesterol',
                   'fbs': 'fasting_bs', 'restecg': 'resting_ecg', 'thalach': 'max_hr',
                   'exang': 'exercise_angina', 'slope': 'st_slope'}
        df = df.rename(columns=col_map)
        
        features = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope']
        # Only use features that exist
        feature_cols = [c for c in features if c in df.columns]
        X = df[feature_cols]
        y = df[schema["target_col"]].astype(int)
        
        csv_path = os.path.join(DATASETS_DIR, "heart_disease_dataset.csv")
        df.to_csv(csv_path, index=False)
        dataset_desc = f"Cleveland Heart Disease - Real Dataset (n={len(df)})"
        features = feature_cols
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    model, scaler, metrics = train_model_with_cv(
        X_train, y_train, X_test, y_test, features,
        "Heart Disease Risk Predictor", dataset_desc, use_class_weight=True
    )
    
    joblib.dump(model, os.path.join(ARTIFACTS_DIR, "heart_model.joblib"))
    joblib.dump(scaler, os.path.join(ARTIFACTS_DIR, "heart_scaler.joblib"))
    with open(os.path.join(ARTIFACTS_DIR, "heart_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"[+] Trained Heart Model: Accuracy={metrics['accuracy']}, AUC={metrics['roc_auc']}, CV_AUC={metrics['cv_roc_auc_mean']}")
    return metrics

def generate_and_train_ckd():
    """Trains Chronic Kidney Disease (CKD) Classifier - UCI CKD (11 features + classification)."""
    schema = {
        "target_col": "class",
        "feature_cols": ['age', 'bp', 'sg', 'al', 'su', 'bgr', 'bu', 'sc', 'sod', 'pot', 'hemo'],
        "missing_values_marker": "?"
    }
    
    df = load_real_or_synthetic("ckd", schema)
    
    if df is None:
        # Synthetic fallback
        n_samples = 1000
        age = np.random.uniform(20, 85, n_samples)
        bp = np.random.normal(76, 13, n_samples).clip(50, 180)
        sg = np.random.choice([1.005, 1.010, 1.015, 1.020, 1.025], n_samples)
        albumin = np.random.choice([0, 1, 2, 3, 4, 5], n_samples, p=[0.6, 0.15, 0.1, 0.08, 0.05, 0.02])
        sugar = np.random.choice([0, 1, 2, 3, 4, 5], n_samples, p=[0.75, 0.1, 0.07, 0.04, 0.02, 0.02])
        bgr = np.random.normal(148, 75, n_samples).clip(70, 480)
        bu = np.random.normal(57, 50, n_samples).clip(10, 390)
        sc = np.random.exponential(1.5, n_samples).clip(0.4, 15.0)
        sod = np.random.normal(137, 10, n_samples).clip(105, 160)
        pot = np.random.normal(4.6, 1.2, n_samples).clip(2.5, 9.0)
        hemo = np.random.normal(12.5, 2.9, n_samples).clip(3.1, 17.8)
        
        logit = (
            0.8 * sc +
            0.02 * bu +
            0.4 * albumin -
            0.4 * (hemo - 13) -
            25 * (sg - 1.015) - 2.2
        )
        prob = 1 / (1 + np.exp(-logit))
        y = (prob > 0.5).astype(int)
        
        features = ['age', 'blood_pressure', 'specific_gravity', 'albumin', 'sugar', 'blood_glucose_random', 'blood_urea', 'serum_creatinine', 'sodium', 'potassium', 'hemoglobin']
        X = pd.DataFrame({
            'age': age, 'blood_pressure': bp, 'specific_gravity': sg,
            'albumin': albumin, 'sugar': sugar, 'blood_glucose_random': bgr,
            'blood_urea': bu, 'serum_creatinine': sc, 'sodium': sod,
            'potassium': pot, 'hemoglobin': hemo
        })
        csv_path = os.path.join(DATASETS_DIR, "ckd_dataset.csv")
        df_save = X.copy()
        df_save['classification'] = y
        df_save.to_csv(csv_path, index=False)
        dataset_desc = "UCI CKD Medical Benchmark - Synthetic Fallback (n=1000)"
    else:
        # Real dataset loaded
        # Handle missing values marked as "?"
        df.replace("?", np.nan, inplace=True)
        # Convert to numeric
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        imputer = SimpleImputer(strategy='median')
        feature_cols = [c for c in schema["feature_cols"] if c in df.columns]
        X = pd.DataFrame(imputer.fit_transform(df[feature_cols]), columns=feature_cols)
        # Target mapping: ckd -> 1, notckd -> 0
        target_map = {'ckd': 1, 'notckd': 0, 1: 1, 0: 0}
        y = df[schema["target_col"]].map(target_map).fillna(0).astype(int)
        
        csv_path = os.path.join(DATASETS_DIR, "ckd_dataset.csv")
        df.to_csv(csv_path, index=False)
        dataset_desc = f"UCI Chronic Kidney Disease - Real Dataset (n={len(df)})"
        features = feature_cols
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    model, scaler, metrics = train_model_with_cv(
        X_train, y_train, X_test, y_test, features,
        "Chronic Kidney Disease Predictor", dataset_desc, use_class_weight=True
    )
    
    joblib.dump(model, os.path.join(ARTIFACTS_DIR, "ckd_model.joblib"))
    joblib.dump(scaler, os.path.join(ARTIFACTS_DIR, "ckd_scaler.joblib"))
    with open(os.path.join(ARTIFACTS_DIR, "ckd_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"[+] Trained CKD Model: Accuracy={metrics['accuracy']}, AUC={metrics['roc_auc']}, CV_AUC={metrics['cv_roc_auc_mean']}")
    return metrics

def generate_and_train_liver():
    """Trains Liver Disease Classifier - Indian Liver Patient Dataset (ILPD) (10 features + outcome)."""
    schema = {
        "target_col": "Dataset",
        "feature_cols": ['Age', 'Gender', 'Total_Bilirubin', 'Direct_Bilirubin', 'Alkaline_Phosphotase', 'Alamine_Aminotransferase', 'Aspartate_Aminotransferase', 'Total_Protiens', 'Albumin', 'Albumin_and_Globulin_Ratio'],
        "missing_values_marker": None
    }
    
    df = load_real_or_synthetic("liver", schema)
    
    if df is None:
        # Synthetic fallback
        n_samples = 1100
        age = np.random.uniform(18, 80, n_samples)
        gender = np.random.choice([0, 1], n_samples, p=[0.25, 0.75])
        tb = np.random.exponential(2.5, n_samples).clip(0.4, 30.0)
        db = (tb * np.random.uniform(0.3, 0.7, n_samples)).clip(0.1, 15.0)
        alkphos = np.random.normal(290, 200, n_samples).clip(60, 1500)
        alt = np.random.exponential(45, n_samples).clip(10, 800)
        ast = (alt * np.random.uniform(0.8, 1.6, n_samples)).clip(10, 900)
        tp = np.random.normal(6.5, 1.1, n_samples).clip(2.7, 9.6)
        alb = np.random.normal(3.1, 0.8, n_samples).clip(0.9, 5.5)
        ag_ratio = (alb / np.maximum(tp - alb, 0.5)).clip(0.3, 2.8)
        
        logit = (
            0.35 * tb +
            0.015 * alt +
            0.01 * ast +
            0.002 * (alkphos - 200) -
            0.8 * alb - 1.4
        )
        prob = 1 / (1 + np.exp(-logit))
        y = (prob > 0.5).astype(int)
        
        features = ['age', 'gender', 'total_bilirubin', 'direct_bilirubin', 'alkaline_phosphotase', 'alamine_aminotransferase', 'aspartate_aminotransferase', 'total_proteins', 'albumin', 'albumin_and_globulin_ratio']
        X = pd.DataFrame({
            'age': age, 'gender': gender, 'total_bilirubin': tb,
            'direct_bilirubin': db, 'alkaline_phosphotase': alkphos,
            'alamine_aminotransferase': alt, 'aspartate_aminotransferase': ast,
            'total_proteins': tp, 'albumin': alb, 'albumin_and_globulin_ratio': ag_ratio
        })
        csv_path = os.path.join(DATASETS_DIR, "liver_dataset.csv")
        df_save = X.copy()
        df_save['outcome'] = y
        df_save.to_csv(csv_path, index=False)
        dataset_desc = "Indian Liver Patient Dataset (ILPD) - Synthetic Fallback (n=1100)"
    else:
        # Real dataset loaded
        # Map column names to lowercase with underscores
        col_map = {
            'Age': 'age', 'Gender': 'gender', 'Total_Bilirubin': 'total_bilirubin',
            'Direct_Bilirubin': 'direct_bilirubin', 'Alkaline_Phosphotase': 'alkaline_phosphotase',
            'Alamine_Aminotransferase': 'alamine_aminotransferase', 'Aspartate_Aminotransferase': 'aspartate_aminotransferase',
            'Total_Protiens': 'total_proteins', 'Albumin': 'albumin', 'Albumin_and_Globulin_Ratio': 'albumin_and_globulin_ratio'
        }
        df = df.rename(columns=col_map)
        # Target: 1 = liver disease, 2 = no disease -> convert to 1/0
        if 'Dataset' in df.columns:
            y = (df['Dataset'] == 2).astype(int)  # 2 means no disease in ILPD
            df = df.drop('Dataset', axis=1)
        
        features = ['age', 'gender', 'total_bilirubin', 'direct_bilirubin', 'alkaline_phosphotase', 
                    'alamine_aminotransferase', 'aspartate_aminotransferase', 'total_proteins', 'albumin', 'albumin_and_globulin_ratio']
        feature_cols = [c for c in features if c in df.columns]
        X = df[feature_cols]
        
        csv_path = os.path.join(DATASETS_DIR, "liver_dataset.csv")
        df['outcome'] = y
        df.to_csv(csv_path, index=False)
        dataset_desc = f"Indian Liver Patient Dataset (ILPD) - Real Dataset (n={len(df)})"
        features = feature_cols
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    model, scaler, metrics = train_model_with_cv(
        X_train, y_train, X_test, y_test, features,
        "Liver Disease Risk Predictor", dataset_desc, use_class_weight=True
    )
    
    joblib.dump(model, os.path.join(ARTIFACTS_DIR, "liver_model.joblib"))
    joblib.dump(scaler, os.path.join(ARTIFACTS_DIR, "liver_scaler.joblib"))
    with open(os.path.join(ARTIFACTS_DIR, "liver_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"[+] Trained Liver Model: Accuracy={metrics['accuracy']}, AUC={metrics['roc_auc']}, CV_AUC={metrics['cv_roc_auc_mean']}")
    return metrics

if __name__ == "__main__":
    print("[*] Beginning training of COIS Tabular Disease Prediction Models...")
    generate_and_train_diabetes()
    generate_and_train_heart()
    generate_and_train_ckd()
    generate_and_train_liver()
    print("[OK] All 4 disease prediction models successfully trained and serialized.")
