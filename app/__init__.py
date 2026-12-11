from flask import Flask
from config import Config
from .extensions import db, migrate, login_manager, mail


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # привязываем расширения к приложению
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)

    # куда перенаправлять неавторизованных (blueprint "auth" появится позже)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Войдите, чтобы открыть эту страницу."

    @app.route("/health")
    def health():
        return {"status": "ok"}

    return app