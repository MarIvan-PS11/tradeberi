from functools import wraps

from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import (User, Advertisement, Category, Photo, Message,
                    Favorite, Review, Transaction)
from utils import get_current_user
from constants import (AD_ACTIVE, AD_SOLD, AD_RESERVED, AD_BLOCKED, AD_STATUS_LABELS)

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# Доступ только для администратора
def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = get_current_user()
        if not user:
            flash('Войдите в аккаунт', 'error')
            return redirect(url_for('auth.login'))
        if not user.is_admin:
            flash('Недостаточно прав', 'error')
            return redirect(url_for('main.index'))
        return view(*args, **kwargs)
    return wrapped


# Таблицы для просмотрщика
TABLES = {
    'users': {
        'title': 'Пользователи', 'model': User, 'pk': 'id_user',
        'columns': [('ID', lambda r: r.id_user), ('Имя', lambda r: r.username),
                    ('Телефон', lambda r: r.phone), ('Email', lambda r: r.email),
                    ('Город', lambda r: r.city), ('Рейтинг', lambda r: r.rating),
                    ('Админ', lambda r: 'да' if r.is_admin else 'нет')],
    },
    'ads': {
        'title': 'Объявления', 'model': Advertisement, 'pk': 'id_advertisement',
        'columns': [('ID', lambda r: r.id_advertisement), ('Заголовок', lambda r: r.title),
                    ('Цена', lambda r: r.price),
                    ('Статус', lambda r: AD_STATUS_LABELS.get(r.status, r.status)),
                    ('Продавец', lambda r: r.seller.username),
                    ('Категория', lambda r: r.category.category_name)],
    },
    'categories': {
        'title': 'Категории', 'model': Category, 'pk': 'id_category',
        'columns': [('ID', lambda r: r.id_category), ('Название', lambda r: r.category_name),
                    ('Родитель', lambda r: r.parent.category_name if r.parent else '—')],
    },
    'photos': {
        'title': 'Фотографии', 'model': Photo, 'pk': 'id_photo',
        'columns': [('ID', lambda r: r.id_photo),
                    ('Объявление', lambda r: r.advertisement.title),
                    ('Путь', lambda r: r.photo_path)],
    },
    'favorites': {
        'title': 'Избранное', 'model': Favorite, 'pk': 'id_favorite',
        'columns': [('ID', lambda r: r.id_favorite), ('Пользователь', lambda r: r.user.username),
                    ('Объявление', lambda r: r.advertisement.title)],
    },
    'reviews': {
        'title': 'Отзывы', 'model': Review, 'pk': 'id_review',
        'columns': [('ID', lambda r: r.id_review), ('Автор', lambda r: r.author.username),
                    ('Объявление', lambda r: r.advertisement.title),
                    ('Оценка', lambda r: r.score)],
    },
    'transactions': {
        'title': 'Сделки', 'model': Transaction, 'pk': 'id_transaction',
        'columns': [('ID', lambda r: r.id_transaction),
                    ('Объявление', lambda r: r.advertisement.title),
                    ('Покупатель', lambda r: r.buyer.username),
                    ('Статус', lambda r: r.delivery_status)],
    },
}


# Сводка
@admin_bp.route('/')
@admin_required
def dashboard():
    counts = {
        'users': User.query.count(),
        'ads': Advertisement.query.count(),
        'active': Advertisement.query.filter_by(status=AD_ACTIVE).count(),
        'blocked': Advertisement.query.filter_by(status=AD_BLOCKED).count(),
        'reviews': Review.query.count(),
        'transactions': Transaction.query.count(),
    }
    return render_template('admin/dashboard.html', counts=counts, tables=TABLES)


# Универсальный список таблицы
@admin_bp.route('/table/<key>')
@admin_required
def table(key):
    meta = TABLES.get(key)
    if not meta:
        flash('Неизвестная таблица', 'error')
        return redirect(url_for('admin.dashboard'))

    query = meta['model'].query
    status_filter = request.args.get('status', '')

    # Фильтр по статусу для объявлений
    if key == 'ads' and status_filter:
        try:
            query = query.filter(Advertisement.status == int(status_filter))
        except ValueError:
            status_filter = ''

    rows = query.all()
    return render_template('admin/table.html', meta=meta, key=key, rows=rows,
                           status_filter=status_filter, status_labels=AD_STATUS_LABELS)


# Удаление строки любой таблицы
@admin_bp.route('/table/<key>/delete/<int:row_id>', methods=['POST'])
@admin_required
def row_delete(key, row_id):
    meta = TABLES.get(key)
    if not meta:
        flash('Неизвестная таблица', 'error')
        return redirect(url_for('admin.dashboard'))

    row = db.session.get(meta['model'], row_id)
    if not row:
        flash('Запись не найдена', 'error')
        return redirect(url_for('admin.table', key=key))

    # Удаление сделки возвращает объявление в активные
    if key == 'transactions':
        row.advertisement.status = AD_ACTIVE

    try:
        db.session.delete(row)
        db.session.commit()
        flash('Запись удалена', 'success')
    except IntegrityError:
        db.session.rollback()
        flash('Нельзя удалить: есть связанные записи', 'error')

    return redirect(url_for('admin.table', key=key))


# Смена статуса объявления (включая блокировку)
@admin_bp.route('/ads/status/<int:ad_id>', methods=['POST'])
@admin_required
def ad_status(ad_id):
    ad = Advertisement.query.get_or_404(ad_id)
    try:
        new_status = int(request.form.get('status'))
    except (TypeError, ValueError):
        new_status = None

    if new_status not in AD_STATUS_LABELS:
        flash('Неверный статус', 'error')
    elif new_status == AD_ACTIVE and ad.transaction:
        flash('Сначала удалите сделку по объявлению', 'error')
    else:
        ad.status = new_status
        db.session.commit()
        flash('Статус: ' + AD_STATUS_LABELS[new_status], 'success')

    return redirect(url_for('admin.table', key='ads'))


# Выдача/снятие прав администратора
@admin_bp.route('/users/toggle/<int:user_id>', methods=['POST'])
@admin_required
def user_toggle(user_id):
    user = User.query.get_or_404(user_id)
    if user.id_user == get_current_user().id_user:
        flash('Нельзя менять свои права', 'error')
    else:
        user.is_admin = not user.is_admin
        db.session.commit()
        flash('Права обновлены', 'success')
    return redirect(url_for('admin.table', key='users'))


# Создание категории
@admin_bp.route('/categories/new', methods=['GET', 'POST'])
@admin_required
def category_new():
    if request.method == 'POST':
        name = request.form.get('category_name', '').strip()
        parent = request.form.get('id_parent_category') or None
        if not name:
            flash('Введите название', 'error')
        else:
            db.session.add(Category(category_name=name,
                                    description=request.form.get('description', '').strip(),
                                    id_parent_category=int(parent) if parent else None))
            try:
                db.session.commit()
                flash('Категория создана', 'success')
                return redirect(url_for('admin.table', key='categories'))
            except IntegrityError:
                db.session.rollback()
                flash('Категория с таким именем уже есть', 'error')
    categories = Category.query.all()
    return render_template('admin/category_form.html', categories=categories, category=None)


# Редактирование категории
@admin_bp.route('/categories/edit/<int:cat_id>', methods=['GET', 'POST'])
@admin_required
def category_edit(cat_id):
    category = Category.query.get_or_404(cat_id)
    if request.method == 'POST':
        name = request.form.get('category_name', '').strip()
        parent = request.form.get('id_parent_category') or None
        if not name:
            flash('Введите название', 'error')
        elif parent and int(parent) == cat_id:
            flash('Категория не может быть родителем самой себя', 'error')
        else:
            category.category_name = name
            category.description = request.form.get('description', '').strip()
            category.id_parent_category = int(parent) if parent else None
            try:
                db.session.commit()
                flash('Категория обновлена', 'success')
                return redirect(url_for('admin.table', key='categories'))
            except IntegrityError:
                db.session.rollback()
                flash('Категория с таким именем уже есть', 'error')
    categories = Category.query.filter(Category.id_category != cat_id).all()
    return render_template('admin/category_form.html', categories=categories, category=category)


# Список переписок для модерации
@admin_bp.route('/chats')
@admin_required
def chats():
    msgs = Message.query.order_by(Message.sent_date.desc()).all()

    dialogs = {}
    for m in msgs:
        a, b = sorted((m.id_sender, m.id_receiver))
        key = (m.id_advertisement, a, b)
        if key not in dialogs:
            dialogs[key] = {
                'ad_id': m.id_advertisement,
                'ad': db.session.get(Advertisement, m.id_advertisement),
                'user_a': db.session.get(User, a),
                'user_b': db.session.get(User, b),
                'count': 0,
                'last': m.sent_date,
            }
        dialogs[key]['count'] += 1

    return render_template('admin/chats.html', dialogs=dialogs.values())


# Просмотр переписки (только чтение)
@admin_bp.route('/chats/<int:ad_id>/<int:user_a>/<int:user_b>')
@admin_required
def chat_view(ad_id, user_a, user_b):
    ad = Advertisement.query.get_or_404(ad_id)
    a = User.query.get_or_404(user_a)
    b = User.query.get_or_404(user_b)

    messages = Message.query.filter(
        Message.id_advertisement == ad_id,
        ((Message.id_sender == user_a) & (Message.id_receiver == user_b)) |
        ((Message.id_sender == user_b) & (Message.id_receiver == user_a))
    ).order_by(Message.sent_date.asc()).all()

    return render_template('admin/chat_view.html', ad=ad, user_a=a, user_b=b, messages=messages)


# Удаление одного сообщения
@admin_bp.route('/messages/delete/<int:message_id>', methods=['POST'])
@admin_required
def message_delete(message_id):
    msg = Message.query.get_or_404(message_id)
    a, b = sorted((msg.id_sender, msg.id_receiver))
    ad_id = msg.id_advertisement

    db.session.delete(msg)
    db.session.commit()
    flash('Сообщение удалено', 'success')
    return redirect(url_for('admin.chat_view', ad_id=ad_id, user_a=a, user_b=b))


# Удаление всей переписки
@admin_bp.route('/chats/delete/<int:ad_id>/<int:user_a>/<int:user_b>', methods=['POST'])
@admin_required
def chat_delete(ad_id, user_a, user_b):
    Message.query.filter(
        Message.id_advertisement == ad_id,
        ((Message.id_sender == user_a) & (Message.id_receiver == user_b)) |
        ((Message.id_sender == user_b) & (Message.id_receiver == user_a))
    ).delete(synchronize_session='fetch')
    db.session.commit()

    flash('Переписка удалена', 'success')
    return redirect(url_for('admin.chats'))