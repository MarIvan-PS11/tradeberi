import os
from flask import Flask, request, redirect, url_for, flash, jsonify
from config import Config
from extensions import db
from routes import register_blueprints
from utils import get_current_user

app = Flask(__name__)
app.config.from_object(Config)

# Папка для фото объявлений
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
register_blueprints(app)

# Действия участника рынка
PARTICIPANT_ENDPOINTS = {
    'ads.add_ad', 'ads.edit_ad', 'ads.delete_ad',
    'chat.chat', 'chat.my_chats',
    'favorites.toggle_favorite', 'favorites.my_favorites',
    'reviews.reviews',
    'deals.reserve_ad', 'deals.my_deals', 'deals.update_deal_status',
    'api.send_message', 'api.delete_message', 'api.delete_chat',
}


@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())


# Разделение ролей
@app.before_request
def block_admin_participation():
    if request.endpoint not in PARTICIPANT_ENDPOINTS:
        return None

    user = get_current_user()
    if not user or not user.is_admin:
        return None

    if request.endpoint.startswith('api.'):
        return jsonify({'error': 'Администратор не участвует в сделках'}), 403

    flash('Администратор не участвует в сделках и переписке', 'error')
    return redirect(url_for('admin.dashboard'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)