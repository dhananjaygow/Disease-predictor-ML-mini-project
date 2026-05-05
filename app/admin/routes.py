import json
from collections import Counter
from functools import wraps

from flask import abort, current_app, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.admin import admin_bp
from app.extensions import db
from app.models import Prediction, User


def admin_required(func):
    @wraps(func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return func(*args, **kwargs)

    return login_required(wrapped)


@admin_bp.route('/')
@admin_required
def dashboard():
    users = User.query.order_by(User.created_at.desc()).all()
    predictions = Prediction.query.order_by(Prediction.created_at.desc()).all()

    disease_counter = Counter([p.top_prediction for p in predictions])

    engine = current_app.config.get('PRED_ENGINE')
    metrics = engine.metrics if engine else {}

    return render_template(
        'admin/dashboard.html',
        users=users,
        total_users=len(users),
        total_predictions=len(predictions),
        disease_labels=json.dumps(list(disease_counter.keys())),
        disease_values=json.dumps(list(disease_counter.values())),
        metrics=metrics,
    )


@admin_bp.route('/toggle-role/<int:user_id>', methods=['POST'])
@admin_required
def toggle_role(user_id):
    target = User.query.get_or_404(user_id)
    if target.id == current_user.id:
        flash('You cannot change your own role.', 'warning')
        return redirect(url_for('admin.dashboard'))

    target.role = 'admin' if target.role == 'user' else 'user'
    db.session.commit()
    flash(f'Updated role for {target.email} to {target.role}.', 'success')
    return redirect(url_for('admin.dashboard'))
