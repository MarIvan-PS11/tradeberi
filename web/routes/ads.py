import os
import time
import uuid

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from urllib.parse import quote_plus

from extensions import db
from models import Advertisement, Category, Photo
from utils import get_current_user
from constants import (AD_ACTIVE, DELIVERY_CITY, DELIVERY_REGION, DELIVERY_RUSSIA, PAYMENT_METHODS)

ads_bp = Blueprint('ads', __name__)


# Ссылка на Яндекс.Карты по городу продавца
def build_map_url(ad):
    city_query = quote_plus(ad.seller.city)
    return f"https://yandex.ru/map-widget/v1/?text={city_query}&z=12"


# Детальная страница
@ads_bp.route('/ad/<int:ad_id>')
def ad_detail(ad_id):
    ad = Advertisement.query.get_or_404(ad_id)
    total_with_city = round(float(ad.price) + DELIVERY_CITY, 2)

    return render_template('ads/ad_detail.html', ad=ad,
                           delivery_city=DELIVERY_CITY,
                           delivery_region=DELIVERY_REGION,
                           delivery_russia=DELIVERY_RUSSIA,
                           total_with_city=total_with_city,
                           payment_methods=PAYMENT_METHODS,
                           map_url=build_map_url(ad))


# Карта на весь экран
@ads_bp.route('/map/<int:ad_id>')
def ad_map(ad_id):
    ad = Advertisement.query.get_or_404(ad_id)
    return render_template('ads/map.html', ad=ad, map_url=build_map_url(ad))


# Создание объявления
@ads_bp.route('/add_ad', methods=['GET', 'POST'])
def add_ad():
    current_user = get_current_user()
    if not current_user:
        flash('Для добавления объявления необходимо войти', 'error')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        price_str = request.form.get('price')
        category_id = request.form.get('category_id')

        # Валидация полей
        if not title or not description:
            flash('Заполните все обязательные поля!', 'error')
            return redirect(url_for('ads.add_ad'))

        # Валидация цены
        try:
            price = float(price_str)
            if price < 0:
                flash('Цена не может быть отрицательной!', 'error')
                return redirect(url_for('ads.add_ad'))
            if price > 99999999.99:
                flash('Цена не может превышать 99 999 999.99 ₽', 'error')
                return redirect(url_for('ads.add_ad'))
        except (ValueError, TypeError):
            flash('Некорректная цена!', 'error')
            return redirect(url_for('ads.add_ad'))

        # Валидация категории
        try:
            category_id = int(category_id)
        except (ValueError, TypeError):
            flash('Выберите категорию', 'error')
            return redirect(url_for('ads.add_ad'))

        # Сохранение фото
        photos = request.files.getlist('photos')
        photo_paths = []
        allowed_ext = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
        for photo in photos:
            if photo and photo.filename:
                ext = os.path.splitext(photo.filename)[1].lower()
                if ext not in allowed_ext:
                    continue
                unique_filename = f"{int(time.time())}_{uuid.uuid4().hex[:8]}{ext}"
                photo.save(os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename))
                photo_paths.append(unique_filename)

        # Объявление
        new_ad = Advertisement(
            title=title, description=description, price=price,
            id_category=category_id, id_user=current_user.id_user, status=AD_ACTIVE
        )
        db.session.add(new_ad)
        db.session.commit()

        # Фото привязываем после получения id объявления
        for filename in photo_paths:
            db.session.add(Photo(id_advertisement=new_ad.id_advertisement, photo_path=f'/uploads/{filename}'))
        db.session.commit()

        flash('Объявление успешно создано!', 'success')
        return redirect(url_for('main.index'))

    categories = Category.query.all()
    return render_template('ads/add_ad.html', categories=categories)


# Редактирование (только автор)
@ads_bp.route('/edit_ad/<int:ad_id>', methods=['GET', 'POST'])
def edit_ad(ad_id):
    current_user = get_current_user()
    if not current_user:
        flash('Войдите, чтобы редактировать объявление', 'error')
        return redirect(url_for('auth.login'))

    ad = Advertisement.query.get_or_404(ad_id)
    if ad.id_user != current_user.id_user:
        flash('Вы можете редактировать только свои объявления', 'error')
        return redirect(url_for('ads.ad_detail', ad_id=ad_id))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        price_str = request.form.get('price')
        category_id = request.form.get('category_id')

        # Валидация полей
        if not title or not description:
            flash('Заполните все обязательные поля!', 'error')
            return redirect(url_for('ads.edit_ad', ad_id=ad_id))

        # Валидация цены
        try:
            price = float(price_str)
            if price < 0:
                flash('Цена не может быть отрицательной!', 'error')
                return redirect(url_for('ads.edit_ad', ad_id=ad_id))
            if price > 99999999.99:
                flash('Цена не может превышать 99 999 999.99 ₽', 'error')
                return redirect(url_for('ads.edit_ad', ad_id=ad_id))
        except (ValueError, TypeError):
            flash('Некорректная цена!', 'error')
            return redirect(url_for('ads.edit_ad', ad_id=ad_id))

        # Валидация категории
        try:
            category_id = int(category_id)
        except (ValueError, TypeError):
            flash('Выберите категорию', 'error')
            return redirect(url_for('ads.edit_ad', ad_id=ad_id))

        # Обновление
        ad.title = title
        ad.description = description
        ad.price = price
        ad.id_category = category_id
        db.session.commit()

        flash('Объявление успешно обновлено!', 'success')
        return redirect(url_for('ads.ad_detail', ad_id=ad_id))

    categories = Category.query.all()
    return render_template('ads/edit_ad.html', ad=ad, categories=categories)


# Удаление (только автор)
@ads_bp.route('/delete_ad/<int:ad_id>', methods=['POST'])
def delete_ad(ad_id):
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('auth.login'))

    ad = Advertisement.query.get_or_404(ad_id)
    if ad.id_user != current_user.id_user:
        flash('Вы можете удалять только свои объявления', 'error')
        return redirect(url_for('ads.ad_detail', ad_id=ad_id))

    # Фото, отзывы и сделки удалятся каскадно
    db.session.delete(ad)
    db.session.commit()

    flash('Объявление успешно удалено', 'success')
    return redirect(url_for('main.index'))