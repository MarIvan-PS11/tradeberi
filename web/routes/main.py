from flask import Blueprint, render_template, request

from models import Advertisement, Category
from constants import AD_ACTIVE

main_bp = Blueprint('main', __name__)


# Главная: список объявлений
@main_bp.route('/')
def index():
    q = Advertisement.query.filter_by(status=AD_ACTIVE)

    # Поиск
    search_term = (request.args.get('search') or '').strip()[:100]
    if search_term:
        q = q.filter(Advertisement.title.ilike(f'%{search_term}%'))

    # Фильтр по категории
    category_filter = request.args.get('category', '').strip()
    if category_filter:
        try:
            q = q.filter(Advertisement.id_category == int(category_filter))
        except ValueError:
            pass

    # Фильтр по цене: от и до
    price_from = request.args.get('price_from', '').strip()
    price_to = request.args.get('price_to', '').strip()
    try:
        if price_from:
            q = q.filter(Advertisement.price >= float(price_from))
    except ValueError:
        price_from = ''
    try:
        if price_to:
            q = q.filter(Advertisement.price <= float(price_to))
    except ValueError:
        price_to = ''

    # Сортировка
    sort_by = request.args.get('sort', 'date_desc')
    if sort_by == 'price_asc':
        q = q.order_by(Advertisement.price.asc())
    elif sort_by == 'price_desc':
        q = q.order_by(Advertisement.price.desc())
    elif sort_by == 'title_asc':
        q = q.order_by(Advertisement.title.asc())
    else:
        q = q.order_by(Advertisement.publication_date.desc())

    ads = q.all()
    categories = Category.query.all()
    return render_template('ads/index.html', ads=ads, categories=categories,
                           search_term=search_term,
                           price_from=price_from, price_to=price_to)