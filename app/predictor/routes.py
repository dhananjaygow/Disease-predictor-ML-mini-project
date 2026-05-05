import json

from flask import current_app, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Prediction
from app.predictor import predictor_bp
from app.utils.recommendations import get_recommendations, map_risk


@predictor_bp.route('/')
@login_required
def predictor_home():
    symptom_list = current_app.config.get('SYMPTOM_COLUMNS', [])
    return render_template('predictor/predictor.html', symptom_list=symptom_list)


@predictor_bp.route('/symptom-checker')
@login_required
def symptom_checker():
    symptom_list = current_app.config.get('SYMPTOM_COLUMNS', [])
    return render_template('predictor/symptom_checker.html', symptom_list=symptom_list)


@predictor_bp.route('/predict', methods=['POST'])
@login_required
def predict():
    engine = current_app.config.get('PRED_ENGINE')
    if not engine or not engine.is_ready:
        flash('Model is not ready. Run training script first.', 'danger')
        return redirect(url_for('predictor.predictor_home'))

    form_data = request.form.to_dict(flat=True)
    symptoms = request.form.getlist('symptoms')
    image_file = request.files.get('pneumonia_image')

    payload = {}
    for col in engine.feature_columns:
        if col in symptoms:
            payload[col] = 1.0
        else:
            payload[col] = float(form_data.get(col, 0) or 0)

    try:
        top_results = engine.predict(payload)
    except Exception as ex:
        flash(f'Prediction failed: {str(ex)}', 'danger')
        return redirect(url_for('predictor.predictor_home'))

    top_prediction = top_results[0]
    risk_level = map_risk(top_prediction['probability'])
    recs = get_recommendations(top_prediction['disease'])

    prediction_record = Prediction(
        user_id=current_user.id,
        top_prediction=top_prediction['disease'],
        confidence=top_prediction['probability'],
        risk_level=risk_level,
        probabilities_json=json.dumps(top_results),
        input_features_json=json.dumps(payload),
    )
    db.session.add(prediction_record)
    db.session.commit()

    if image_file and image_file.filename:
        flash('Pneumonia image received. Advanced image model hook can be integrated in app/predictor/routes.py.', 'info')

    return render_template(
        'predictor/result.html',
        top_results=top_results,
        risk_level=risk_level,
        recommendations=recs,
    )


@predictor_bp.route('/api/symptoms')
@login_required
def symptoms_api():
    q = request.args.get('q', '').lower()
    symptom_list = current_app.config.get('SYMPTOM_COLUMNS', [])

    if not q:
        return jsonify(symptom_list[:25])
    return jsonify([s for s in symptom_list if q in s.lower()][:25])


@predictor_bp.route('/api/predict', methods=['POST'])
@login_required
def predict_api():
    engine = current_app.config.get('PRED_ENGINE')
    if not engine or not engine.is_ready:
        return jsonify({'error': 'Model unavailable'}), 503

    data = request.get_json(silent=True) or {}
    payload = {col: float(data.get(col, 0.0)) for col in engine.feature_columns}
    top_results = engine.predict(payload)
    return jsonify({'top_predictions': top_results})
