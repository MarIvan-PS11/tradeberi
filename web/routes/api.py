from flask import Blueprint, request, jsonify
from utils import get_current_user, clean_query

from extensions import db
from models import Advertisement, Message
from utils import get_current_user
from constants import CITIES, AD_ACTIVE

api_bp = Blueprint('api', __name__)


# Подсказки городов
@api_bp.route('/api/city_suggestions')
def city_suggestions():
    query = request.args.get('q', '').strip()
    if len(query) < 2:
        return jsonify([])
    suggestions = [city for city in CITIES if city.lower().startswith(query.lower())]
    return jsonify(suggestions[:10])


# Подсказки поиска: уникальные заголовки активных объявлений
@api_bp.route('/api/search_suggestions')
def search_suggestions():
    query = clean_query(request.args.get('q'))
    if len(query) < 2:
        return jsonify([])

    rows = db.session.query(Advertisement.title).filter(
        Advertisement.status == AD_ACTIVE,
        Advertisement.title.ilike(f'%{query}%')
    ).distinct().limit(10).all()

    return jsonify([row[0] for row in rows])


# Отправка сообщения
@api_bp.route('/api/send_message', methods=['POST'])
def send_message():
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'Не авторизован'}), 401

    data = request.json
    seller_id = data.get('seller_id')
    ad_id = data.get('ad_id')
    text = data.get('text', '').strip()

    if not text:
        return jsonify({'error': 'Пустое сообщение'}), 400
    if seller_id == current_user.id_user:
        return jsonify({'error': 'Нельзя писать себе'}), 400

    msg = Message(
        id_sender=current_user.id_user,
        id_receiver=seller_id,
        id_advertisement=ad_id,
        message_text=text
    )
    db.session.add(msg)
    db.session.commit()

    return jsonify({
        'id': msg.id_message,
        'text': msg.message_text,
        'time': msg.sent_date.strftime('%H:%M'),
        'sender_id': msg.id_sender
    })


# Удаление сообщения
@api_bp.route('/api/delete_message/<int:message_id>', methods=['POST'])
def delete_message(message_id):
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'Не авторизован'}), 401

    msg = Message.query.get_or_404(message_id)
    if msg.id_sender != current_user.id_user and msg.id_receiver != current_user.id_user:
        return jsonify({'error': 'Нет доступа'}), 403

    db.session.delete(msg)
    db.session.commit()
    return jsonify({'success': True})


# Удаление чата
@api_bp.route('/api/delete_chat/<int:seller_id>/<int:ad_id>', methods=['POST'])
def delete_chat(seller_id, ad_id):
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'Не авторизован'}), 401

    Message.query.filter(
        Message.id_advertisement == ad_id,
        ((Message.id_sender == current_user.id_user) & (Message.id_receiver == seller_id)) |
        ((Message.id_sender == seller_id) & (Message.id_receiver == current_user.id_user))
    ).delete(synchronize_session='fetch')
    db.session.commit()
    return jsonify({'success': True})