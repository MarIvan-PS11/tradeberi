from flask import session
from extensions import db
from models import User


# Текущий пользователь из сессии
def get_current_user():
    user_id = session.get('user_id')
    if user_id:
        return db.session.get(User, user_id)
    return None


# Обрезка и очистка поискового ввода
def clean_query(value, max_len=100):
    return (value or '').strip()[:max_len]