from flask import Blueprint, render_template, request, redirect, url_for, flash

from extensions import db
from models import Advertisement, User, Review
from utils import get_current_user

reviews_bp = Blueprint('reviews', __name__)


# Отзывы: просмотр и добавление
@reviews_bp.route('/reviews/<int:ad_id>', methods=['GET', 'POST'])
def reviews(ad_id):
    current_user = get_current_user()
    ad = Advertisement.query.get_or_404(ad_id)

    if request.method == 'POST':
        if not current_user:
            flash('Войдите, чтобы оставить отзыв', 'error')
            return redirect(url_for('auth.login'))

        if ad.seller.id_user == current_user.id_user:
            flash('Нельзя оставить отзыв самому себе!', 'error')
            return redirect(url_for('reviews.reviews', ad_id=ad_id))

        # Оценка
        score = request.form.get('score')
        text = request.form.get('review_text', '').strip()
        try:
            score = int(score)
            if score < 1 or score > 5:
                raise ValueError
        except (ValueError, TypeError):
            flash('Оценка должна быть целым числом от 1 до 5', 'error')
            return redirect(url_for('reviews.reviews', ad_id=ad_id))

        # Один отзыв на объявление от пользователя
        existing = Review.query.filter_by(
            id_author=current_user.id_user,
            id_advertisement=ad_id
        ).first()
        if existing:
            flash('Вы уже оставляли отзыв на это объявление', 'error')
            return redirect(url_for('reviews.reviews', ad_id=ad_id))

        db.session.add(Review(
            id_author=current_user.id_user,
            id_advertisement=ad_id,
            score=score,
            review_text=text
        ))
        db.session.commit()

        flash('Отзыв добавлен! Рейтинг продавца обновлён (триггер).', 'success')
        return redirect(url_for('reviews.reviews', ad_id=ad_id))

    reviews_list = Review.query.filter_by(id_advertisement=ad_id)\
        .join(User).order_by(Review.created_date.desc()).all()

    return render_template('reviews/reviews.html', ad=ad, reviews_list=reviews_list)