from flask import Flask

from config import Config
from app.extensions import db, login_manager, migrate
from app.ml.engine import PredictionEngine, load_symptom_features


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    app.config['PRED_ENGINE'] = PredictionEngine(app.config['MODEL_DIR'])
    app.config['SYMPTOM_COLUMNS'] = load_symptom_features(app.config['MODEL_DIR'])

    from app.auth.routes import auth_bp
    from app.main.routes import main_bp
    from app.predictor.routes import predictor_bp
    from app.admin.routes import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(predictor_bp, url_prefix='/predictor')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    with app.app_context():
        db.create_all()

    return app
