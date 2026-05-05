# MediPredict AI - Machine Learning Disease Prediction System

Production-style Flask web application for multi-disease prediction with authentication, dashboard analytics, and modern responsive UI.

## Features
- Multi-disease top-3 prediction with confidence scores
- Smart symptom checker with search and multi-select
- Recommendations: risk level, precautions, diet, exercise, doctor guidance
- Authentication: register, login, logout, forgot/reset password, profile
- Prediction history per user
- Admin dashboard with user management overview and disease trend analytics
- ML pipeline: SMOTE, cross-validation, GridSearchCV, multi-model comparison (RF, XGBoost, LightGBM, SVM, Logistic Regression, Gradient Boosting)
- Chart.js visualizations
- Dark/light mode toggle

## Tech Stack
- Backend: Flask, SQLAlchemy, Flask-Login
- ML: scikit-learn, imbalanced-learn, XGBoost, LightGBM
- Frontend: HTML, Bootstrap 5, CSS, JavaScript, Chart.js
- Database: SQLite (can be replaced with PostgreSQL in production)

## Setup
1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Train models:
   ```bash
   python scripts/train_models.py
   ```
4. Run app:
   ```bash
   flask --app app.py run
   ```

## Create Admin User
```bash
flask --app app.py create-admin
```

## Production Hardening Checklist
- Replace `SECRET_KEY` and move to environment variables
- Use PostgreSQL and managed backups
- Enable HTTPS and secure cookies
- Integrate email provider for password reset links
- Add audit logs and rate limiting
- Add CI tests + model monitoring + dataset drift checks

## Notes on Data
The included training script generates a structured synthetic healthcare dataset to allow offline reproducible setup.
For clinical-grade deployment, replace with validated Kaggle/UCI/hospital datasets under `data/` and retrain.

## Disclaimer
This system is for educational and decision-support use only. It is not a replacement for licensed medical diagnosis.
