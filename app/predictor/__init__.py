from flask import Blueprint

predictor_bp = Blueprint('predictor', __name__)

from app.predictor import routes  # noqa: E402,F401
