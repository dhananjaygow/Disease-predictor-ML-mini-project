import json
import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


DISEASES = [
    'Diabetes',
    'Heart Disease',
    'Liver Disease',
    'Kidney Disease',
    'Parkinsons Disease',
    'Breast Cancer',
    'Pneumonia',
]

SYMPTOM_COLUMNS = [
    'fatigue', 'fever', 'cough', 'shortness_of_breath', 'chest_pain', 'dizziness',
    'nausea', 'vomiting', 'abdominal_pain', 'yellow_eyes', 'swelling', 'tremor',
    'muscle_stiffness', 'speech_changes', 'frequent_urination', 'thirst',
    'blurred_vision', 'weight_loss', 'high_bp_symptom', 'palpitations',
    'edema', 'back_pain', 'blood_in_urine', 'loss_of_appetite', 'jaundice',
    'confusion', 'persistent_headache', 'breast_lump', 'nipple_discharge',
    'wheezing', 'chills', 'night_sweats', 'joint_pain', 'weakness', 'infection_history'
]

CLINICAL_COLUMNS = [
    'age', 'bmi', 'blood_pressure', 'glucose', 'cholesterol', 'heart_rate',
    'smoking', 'alcohol', 'oxygen_saturation', 'creatinine', 'alt', 'ast',
    'platelet_count', 'wbc_count'
]

ALL_FEATURES = CLINICAL_COLUMNS + SYMPTOM_COLUMNS
PARALLEL_FALLBACK_ACTIVE = False


def _disease_profile(disease_idx):
    base = {
        'age': 35,
        'bmi': 24,
        'blood_pressure': 120,
        'glucose': 95,
        'cholesterol': 180,
        'heart_rate': 76,
        'smoking': 0,
        'alcohol': 0,
        'oxygen_saturation': 97,
        'creatinine': 0.9,
        'alt': 30,
        'ast': 28,
        'platelet_count': 240,
        'wbc_count': 7.0,
    }

    symptom_map = {
        0: ['frequent_urination', 'thirst', 'blurred_vision', 'fatigue'],
        1: ['chest_pain', 'shortness_of_breath', 'palpitations', 'high_bp_symptom'],
        2: ['abdominal_pain', 'yellow_eyes', 'jaundice', 'loss_of_appetite'],
        3: ['edema', 'blood_in_urine', 'back_pain', 'fatigue'],
        4: ['tremor', 'muscle_stiffness', 'speech_changes', 'weakness'],
        5: ['breast_lump', 'nipple_discharge', 'weight_loss', 'night_sweats'],
        6: ['fever', 'cough', 'wheezing', 'chills', 'shortness_of_breath'],
    }

    if disease_idx == 0:
        base.update({'age': 52, 'bmi': 31, 'glucose': 165, 'cholesterol': 210, 'blood_pressure': 138})
    elif disease_idx == 1:
        base.update({'age': 58, 'blood_pressure': 150, 'cholesterol': 245, 'smoking': 1, 'heart_rate': 92})
    elif disease_idx == 2:
        base.update({'age': 48, 'alt': 88, 'ast': 93, 'alcohol': 1, 'wbc_count': 8.4})
    elif disease_idx == 3:
        base.update({'age': 56, 'creatinine': 2.2, 'blood_pressure': 145, 'edema': 1})
    elif disease_idx == 4:
        base.update({'age': 63, 'heart_rate': 70, 'bmi': 23})
    elif disease_idx == 5:
        base.update({'age': 49, 'platelet_count': 260, 'wbc_count': 8.8})
    elif disease_idx == 6:
        base.update({'age': 44, 'oxygen_saturation': 90, 'wbc_count': 12.2, 'heart_rate': 98})

    return base, symptom_map[disease_idx]


def generate_dataset(n_samples=8400, random_state=42):
    rng = np.random.default_rng(random_state)
    rows = []
    y = []

    for idx, disease in enumerate(DISEASES):
        class_size = n_samples // len(DISEASES)
        profile, key_symptoms = _disease_profile(idx)

        for _ in range(class_size):
            row = {}
            for col in CLINICAL_COLUMNS:
                noise = rng.normal(0, 1)
                row[col] = profile[col] + noise * (2 if col in ['age', 'bmi'] else 4)

            row['smoking'] = np.clip(round(profile.get('smoking', 0) + rng.normal(0, 0.3)), 0, 1)
            row['alcohol'] = np.clip(round(profile.get('alcohol', 0) + rng.normal(0, 0.3)), 0, 1)

            for s in SYMPTOM_COLUMNS:
                p = 0.75 if s in key_symptoms else 0.12
                row[s] = int(rng.random() < p)

            if rng.random() < 0.02:
                miss_col = rng.choice(ALL_FEATURES)
                row[miss_col] = np.nan

            rows.append(row)
            y.append(disease)

    df = pd.DataFrame(rows)
    return df, np.array(y)


def clean_dataset(df: pd.DataFrame, y: np.ndarray):
    df = df.copy()
    df['_target'] = y
    df = df.drop_duplicates()

    for col in CLINICAL_COLUMNS:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        low = q1 - 1.5 * iqr
        high = q3 + 1.5 * iqr
        df[col] = df[col].clip(lower=low, upper=high)

    y_clean = df.pop('_target').to_numpy()
    return df, y_clean


def model_candidates(fast_mode=False):
    candidates = {
        'RandomForest': (
            RandomForestClassifier(random_state=42, n_jobs=-1),
            {
                'model__n_estimators': [120] if fast_mode else [250],
                'model__max_depth': [12] if fast_mode else [None, 12],
                'model__min_samples_split': [2] if fast_mode else [2, 6],
            },
        ),
        'GradientBoosting': (
            GradientBoostingClassifier(random_state=42),
            {
                'model__n_estimators': [120] if fast_mode else [180, 260],
                'model__learning_rate': [0.08] if fast_mode else [0.05, 0.1],
                'model__max_depth': [2] if fast_mode else [2, 3],
            },
        ),
        'SVM': (
            SVC(probability=True, random_state=42),
            {
                'model__C': [1] if fast_mode else [1, 3],
                'model__kernel': ['rbf'],
                'model__gamma': ['scale'],
            },
        ),
        'LogisticRegression': (
            LogisticRegression(max_iter=2500, n_jobs=1 if fast_mode else -1),
            {
                'model__C': [1.0] if fast_mode else [0.8, 1.2],
                'model__solver': ['lbfgs'],
            },
        ),
    }

    if fast_mode:
        return candidates

    try:
        from xgboost import XGBClassifier

        candidates['XGBoost'] = (
            XGBClassifier(
                random_state=42,
                eval_metric='mlogloss',
                tree_method='hist',
                n_estimators=240,
                n_jobs=-1,
            ),
            {
                'model__max_depth': [4, 6],
                'model__learning_rate': [0.05, 0.1],
                'model__subsample': [0.8, 1.0],
            },
        )
    except Exception:
        pass

    try:
        from lightgbm import LGBMClassifier

        candidates['LightGBM'] = (
            LGBMClassifier(random_state=42, n_estimators=280),
            {
                'model__num_leaves': [31, 63],
                'model__learning_rate': [0.03, 0.08],
                'model__max_depth': [-1, 8],
            },
        )
    except Exception:
        pass

    return candidates


def parse_args():
    parser = argparse.ArgumentParser(description='Train disease prediction models.')
    parser.add_argument(
        '--fast',
        action='store_true',
        help='Use faster training profile (smaller dataset and lighter hyperparameter search).',
    )
    return parser.parse_args()


def evaluate_model(model, x_test, y_test):
    preds = model.predict(x_test)
    probs = model.predict_proba(x_test)
    return {
        'accuracy': round(float(accuracy_score(y_test, preds)), 4),
        'precision': round(float(precision_score(y_test, preds, average='weighted', zero_division=0)), 4),
        'recall': round(float(recall_score(y_test, preds, average='weighted', zero_division=0)), 4),
        'f1': round(float(f1_score(y_test, preds, average='weighted', zero_division=0)), 4),
        'roc_auc': round(float(roc_auc_score(y_test, probs, multi_class='ovr', average='weighted')), 4),
    }


def fit_grid_search_with_fallback(pipeline, params, cv, x_train, y_train):
    """Fit with parallel workers first, then retry in-process if OS blocks process spawn."""
    global PARALLEL_FALLBACK_ACTIVE
    n_jobs = 1 if PARALLEL_FALLBACK_ACTIVE else -1
    if PARALLEL_FALLBACK_ACTIVE:
        model_step = pipeline.named_steps.get('model')
        if model_step is not None and hasattr(model_step, 'n_jobs'):
            model_step.set_params(n_jobs=1)
    search = GridSearchCV(
        pipeline,
        param_grid=params,
        scoring='f1_weighted',
        cv=cv,
        n_jobs=n_jobs,
        verbose=0,
    )

    try:
        search.fit(x_train, y_train)
        return search
    except PermissionError:
        if PARALLEL_FALLBACK_ACTIVE:
            raise
        PARALLEL_FALLBACK_ACTIVE = True
        print('Parallel fit blocked by OS permissions. Switching all remaining models to n_jobs=1...')

    model_step = pipeline.named_steps.get('model')
    if model_step is not None and hasattr(model_step, 'n_jobs'):
        model_step.set_params(n_jobs=1)

    search = GridSearchCV(
        pipeline,
        param_grid=params,
        scoring='f1_weighted',
        cv=cv,
        n_jobs=1,
        verbose=0,
    )
    search.fit(x_train, y_train)
    return search


def main():
    args = parse_args()
    fast_mode = args.fast

    base_dir = Path(__file__).resolve().parents[1]
    model_dir = base_dir / 'ml_models'
    model_dir.mkdir(parents=True, exist_ok=True)

    sample_size = 2800 if fast_mode else 8400
    cv_splits = 3 if fast_mode else 4
    print(f"Generating dataset... (mode={'fast' if fast_mode else 'full'}, samples={sample_size})")
    x, y = generate_dataset(n_samples=sample_size)
    x, y = clean_dataset(x, y)
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y_encoded,
        test_size=0.2,
        random_state=42,
        stratify=y_encoded,
    )

    cv = StratifiedKFold(n_splits=cv_splits, shuffle=True, random_state=42)
    candidates = model_candidates(fast_mode=fast_mode)

    reports = {}
    best_name = None
    best_model = None
    best_f1 = -1.0

    for model_name, (estimator, params) in candidates.items():
        print(f'Training {model_name}...')
        pipeline = ImbPipeline(
            steps=[
                ('imputer', SimpleImputer(strategy='median')),
                ('scaler', StandardScaler()),
                ('smote', SMOTE(random_state=42)),
                ('model', estimator),
            ]
        )

        search = fit_grid_search_with_fallback(pipeline, params, cv, x_train, y_train)

        metrics = evaluate_model(search.best_estimator_, x_test, y_test)
        reports[model_name] = {
            'best_params': search.best_params_,
            **metrics,
        }
        print(f"Completed {model_name} | f1={metrics['f1']} | accuracy={metrics['accuracy']}")

        if metrics['f1'] > best_f1:
            best_f1 = metrics['f1']
            best_name = model_name
            best_model = search.best_estimator_

    if best_model is None:
        raise RuntimeError('No model could be trained.')

    model_path = model_dir / 'best_multidisease_model.joblib'
    joblib.dump(best_model, model_path)

    best_metrics = reports[best_name]
    metadata = {
        'feature_columns': ALL_FEATURES,
        'symptom_columns': SYMPTOM_COLUMNS,
        'class_names': label_encoder.classes_.tolist(),
        'metrics': {
            'best_model': best_name,
            'accuracy': best_metrics['accuracy'],
            'precision': best_metrics['precision'],
            'recall': best_metrics['recall'],
            'f1': best_metrics['f1'],
            'roc_auc': best_metrics['roc_auc'],
        },
    }

    (model_dir / 'model_metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    (model_dir / 'all_model_reports.json').write_text(json.dumps(reports, indent=2), encoding='utf-8')

    print(f'Best model: {best_name}')
    print(f"Metrics: {json.dumps(metadata['metrics'], indent=2)}")
    print(f'Model saved to: {model_path}')


if __name__ == '__main__':
    main()
