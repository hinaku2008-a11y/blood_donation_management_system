from pathlib import Path
from flask import Flask
from config import Config
from .extensions import db, login_manager, csrf

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .models import User
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .donor.routes import donor_bp
    from .recipient.routes import recipient_bp
    from .admin.routes import admin_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(donor_bp, url_prefix="/donor")
    app.register_blueprint(recipient_bp, url_prefix="/recipient")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    with app.app_context():
        db.create_all()

    return app
