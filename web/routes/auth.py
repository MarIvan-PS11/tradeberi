import hashlib
import re

from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from extensions import db
from models import User
from constants import CITIES

auth_bp = Blueprint('auth', __name__)


# Вход
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user and user.password_hash == hashlib.md5(password.encode()).hexdigest():
            session['user_id'] = user.id_user
            session['username'] = user.username
            flash(f'С возвращением, {user.username}!', 'success')
            return redirect(url_for('main.index'))

        flash('Неверный логин или пароль', 'error')

    return render_template('auth/login.html')


# Регистрация
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password')
        city = request.form.get('city', '').strip()

        errors = {}

        # Обязательные поля
        if not username:
            errors['username'] = 'Имя пользователя обязательно'
        elif len(username) < 3:
            errors['username'] = 'Имя должно содержать минимум 3 символа'

        if not phone:
            errors['phone'] = 'Телефон обязателен'
        elif not phone.replace('+', '').replace('-', '').replace(' ', '').isdigit():
            errors['phone'] = 'Телефон должен содержать только цифры'

        if not password:
            errors['password'] = 'Пароль обязателен'
        elif len(password) < 6:
            errors['password'] = 'Пароль должен содержать минимум 6 символов'

        # Email обязателен
        if not email:
            errors['email'] = 'Email обязателен'
        elif not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
            errors['email'] = 'Некорректный формат email'

        # Город (необязательно)
        if city:
            if not re.match(r'^[А-Яа-яA-Za-z\s\-]{2,}$', city):
                errors['city'] = 'Город должен содержать только буквы (минимум 2 символа)'
            elif city.title() not in CITIES:
                # Мягкая проверка: предупреждаем, но разрешаем
                flash(f'Город "{city}" не найден в списке крупных городов. Убедитесь, что ввели правильно.', 'error')

        if errors:
            flash('Исправьте ошибки в форме', 'error')
            return render_template('auth/register.html', username=username, phone=phone,
                                   email=email, city=city, errors=errors)

        # Уникальность
        if User.query.filter_by(username=username).first():
            errors['username'] = 'Такое имя уже занято'
        if email and User.query.filter_by(email=email).first():
            errors['email'] = 'Email уже зарегистрирован'
        if User.query.filter_by(phone=phone).first():
            errors['phone'] = 'Телефон уже зарегистрирован'

        if errors:
            flash('Исправьте ошибки в форме', 'error')
            return render_template('auth/register.html', username=username, phone=phone,
                                   email=email, city=city, errors=errors)

        # Создание пользователя
        new_user = User(
            username=username,
            phone=phone,
            email=email,
            password_hash=hashlib.md5(password.encode()).hexdigest(),
            city=city if city else 'Не указан',
            rating=0.00
        )
        db.session.add(new_user)
        db.session.commit()

        flash('Регистрация успешна! Войдите.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


# Выход
@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.index'))