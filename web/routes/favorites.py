from flask import Blueprint, render_template, request, redirect, url_for, flash

from extensions import db
from models import Advertisement, User, Category, Favorite
from utils import get_current_user

favorites_bp = Blueprint('favorites', __name__)


# Добавить/убрать из избранного
@favorites_bp.route('/favorite/<int:ad_id>')
def toggle_favorite(ad_id):
    current_user = get_current_user()
    if not current_user:
        flash('Войдите, чтобы добавлять в избранное', 'error')
        return redirect(url_for('auth.login'))

    existing = Favorite.query.filter_by(
        id_user=current_user.id_user,
        id_advertisement=ad_id
    ).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash('Удалено из избранного', 'success')
    else:
        db.session.add(Favorite(id_user=current_user.id_user, id_advertisement=ad_id))
        db.session.commit()
        flash('Добавлено в избранное', 'success')

    return redirect(request.referrer or url_for('main.index'))


# Список избранного
@favorites_bp.route('/my_favorites')
def my_favorites():
    current_user = get_current_user()
    if not current_user:
        flash('Войдите, чтобы видеть избранное', 'error')
        return redirect(url_for('auth.login'))

    favorites = Favorite.query.filter_by(id_user=current_user.id_user)\
        .join(Advertisement).join(User).join(Category)\
        .order_by(Favorite.added_date.desc()).all()

    return render_template('favorites/my_favorites.html', favorites=favorites)