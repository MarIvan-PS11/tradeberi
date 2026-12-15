from flask import Blueprint, render_template
from sqlalchemy import func, text

from extensions import db
from models import Advertisement, Category
from constants import AD_ACTIVE

reports_bp = Blueprint('reports', __name__)


# Аналитика по категориям
@reports_bp.route('/reports')
def reports():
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

    return render_template('reports/reports.html', stats=stats, top_sellers=top_sellers)