import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    base_dir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(base_dir, "santi_delivery.db")

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "santi-dev-secret-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        from . import models  # noqa: WPS433
        db.create_all()
        models.seed_data()

        from .routes import bp  # noqa: WPS433
        app.register_blueprint(bp)

    return app


app = create_app()
