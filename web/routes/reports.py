from flask import Blueprint, render_template, redirect, url_for, flash
from sqlalchemy import func, text

from extensions import db
from models import Advertisement, Category, Message, Transaction
from constants import AD_ACTIVE
from utils import get_current_user

reports_bp = Blueprint('reports', __name__)


# Аналитика
@reports_bp.route('/reports')
def reports():
    user = get_current_user()
    if not user:
        flash('Войдите в аккаунт', 'error')
        return redirect(url_for('auth.login'))
    if not user.is_admin:
        flash('Аналитика доступна только администратору', 'error')
        return redirect(url_for('main.index'))

    # Статистика по категориям
    stats = db.session.query(
        Category.category_name,
        func.count(Advertisement.id_advertisement).label('ads_count'),
        func.round(func.avg(Advertisement.price), 2).label('avg_price')
    ).outerjoin(
        Advertisement,
        (Category.id_category == Advertisement.id_category) & (Advertisement.status == AD_ACTIVE)
    ).group_by(Category.id_category, Category.category_name
    ).order_by(func.count(Advertisement.id_advertisement).desc()).all()

    # Топ продавцов
    top_sellers = db.session.execute(text("""
        SELECT u.username, u.city, ROUND(u.rating, 2) AS rating,
               COUNT(DISTINCT r.id_review) AS reviews_count
        FROM Users u
        JOIN Advertisements a ON a.id_user = u.id_user
        JOIN Reviews r ON r.id_advertisement = a.id_advertisement
        GROUP BY u.id_user, u.username, u.city, u.rating
        HAVING reviews_count >= :min_reviews
        ORDER BY rating DESC
        LIMIT 5
    """), {'min_reviews': 1}).mappings().all()

    # Воронка сделки
    funnel = [
        ('Активные объявления', Advertisement.query.filter_by(status=AD_ACTIVE).count()),
        ('Сообщения в чатах', Message.query.count()),
        ('Сделки', Transaction.query.count()),
        ('Завершено (Доставлено)', Transaction.query.filter_by(delivery_status='Доставлено').count()),
    ]

    return render_template('reports/reports.html',
                           stats=stats, top_sellers=top_sellers, funnel=funnel)