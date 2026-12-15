from flask import Blueprint, render_template, redirect, url_for, flash

from extensions import db
from models import Advertisement, User, Message
from utils import get_current_user

chat_bp = Blueprint('chat', __name__)


# Страница чата
@chat_bp.route('/chat/<int:seller_id>/<int:ad_id>')
def chat(seller_id, ad_id):
    current_user = get_current_user()
    if not current_user:
        flash('Войдите, чтобы писать сообщения', 'error')
        return redirect(url_for('auth.login'))

    if seller_id == current_user.id_user:
        flash('Нельзя писать сообщения самому себе', 'error')
        return redirect(url_for('ads.ad_detail', ad_id=ad_id))

    seller = User.query.get_or_404(seller_id)
    ad = Advertisement.query.get_or_404(ad_id)

    # Переписка двух пользователей по объявлению
    messages = Message.query.filter(
        Message.id_advertisement == ad_id,
        ((Message.id_sender == current_user.id_user) & (Message.id_receiver == seller_id)) |
        ((Message.id_sender == seller_id) & (Message.id_receiver == current_user.id_user))
    ).order_by(Message.sent_date.asc()).all()

    return render_template('chat/chat.html', seller=seller, ad=ad, messages=messages)


# Список чатов
@chat_bp.route('/my_chats')
def my_chats():
    current_user = get_current_user()
    if not current_user:
        flash('Войдите, чтобы видеть сообщения', 'error')
        return redirect(url_for('auth.login'))

    msgs = Message.query.filter(
        (Message.id_sender == current_user.id_user) |
        (Message.id_receiver == current_user.id_user)
    ).order_by(Message.sent_date.desc()).all()

    # По одному чату на пару (объявление, собеседник), последнее сообщение
    seen = set()
    chats = []
    for m in msgs:
        partner_id = m.id_receiver if m.id_sender == current_user.id_user else m.id_sender
        key = (m.id_advertisement, partner_id)
        if key in seen:
            continue
        seen.add(key)
        chats.append({
            'partner': db.session.get(User, partner_id),
            'ad': db.session.get(Advertisement, m.id_advertisement),
            'last_msg': m
        })

    return render_template('chat/my_chats.html', chats=chats)