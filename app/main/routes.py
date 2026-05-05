import json
from collections import Counter

from flask import current_app, render_template
from flask_login import current_user, login_required

from app.main import main_bp
from app.models import Prediction


@main_bp.route('/')
def home():
    return render_template('main/home.html')


@main_bp.route('/about')
def about():
    return render_template('main/about.html')


@main_bp.route('/contact')
def contact():
    return render_template('main/contact.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    history = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.created_at.desc()).all()
    total = len(history)
    avg_confidence = round(sum(p.confidence for p in history) / total, 3) if total else 0

    disease_count = Counter([p.top_prediction for p in history])
    trend_labels = list(disease_count.keys())
    trend_values = list(disease_count.values())

    engine = current_app.config.get('PRED_ENGINE')
    metrics = engine.metrics if engine else {}

    return render_template(
        'main/dashboard.html',
        total_predictions=total,
        avg_confidence=avg_confidence,
        trend_labels=json.dumps(trend_labels),
        trend_values=json.dumps(trend_values),
        metrics=metrics,
    )


@main_bp.route('/history')
@login_required
def history():
    records = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.created_at.desc()).all()
    return render_template('main/history.html', records=records)
