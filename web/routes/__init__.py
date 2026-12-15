from routes.main import main_bp
from routes.auth import auth_bp
from routes.ads import ads_bp
from routes.chat import chat_bp
from routes.favorites import favorites_bp
from routes.reviews import reviews_bp
from routes.deals import deals_bp
from routes.reports import reports_bp
from routes.api import api_bp
from routes.admin import admin_bp


# Подключение всех модулей роутов
def register_blueprints(app):
    blueprints = (main_bp, auth_bp, ads_bp, chat_bp, favorites_bp,
                  reviews_bp, deals_bp, reports_bp, api_bp, admin_bp)
    for bp in blueprints:
        app.register_blueprint(bp)