from flask import Blueprint, render_template, request, redirect, url_for, flash

from extensions import db
from models import Advertisement, Transaction
from utils import get_current_user
from constants import (AD_ACTIVE, AD_SOLD, AD_RESERVED, PAYMENT_METHODS,
                       DEAL_STATUSES, DEAL_ACTIVE, DEAL_ARCHIVE, DEAL_STATUS_CLASSES)

deals_bp = Blueprint('deals', __name__)


# Бронирование объявления
@deals_bp.route('/reserve/<int:ad_id>', methods=['POST'])
def reserve_ad(ad_id):
    current_user = get_current_user()
    if not current_user:
        flash('Войдите, чтобы забронировать', 'error')
        return redirect(url_for('auth.login'))

    ad = Advertisement.query.get_or_404(ad_id)

    if ad.id_user == current_user.id_user:
        flash('Нельзя забронировать своё объявление', 'error')
        return redirect(url_for('ads.ad_detail', ad_id=ad_id))

    if ad.status != AD_ACTIVE:
        flash('Объявление уже не активно', 'error')
        return redirect(url_for('ads.ad_detail', ad_id=ad_id))

    existing = Transaction.query.filter_by(id_advertisement=ad_id).first()
    if existing:
        flash('Это объявление уже забронировано', 'error')
        return redirect(url_for('ads.ad_detail', ad_id=ad_id))

    payment_method = request.form.get('payment_method', PAYMENT_METHODS[0])

    try:
        new_transaction = Transaction(
            id_advertisement=ad_id,
            id_buyer=current_user.id_user,
            delivery_status='Оформлено',
            payment_method=payment_method
        )
        db.session.add(new_transaction)
        ad.status = AD_RESERVED
        db.session.commit()
        flash('Объявление забронировано! Свяжитесь с продавцом для встречи.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Ошибка: {str(e)}', 'error')

    return redirect(url_for('ads.ad_detail', ad_id=ad_id))


# Мои сделки: активные и архив
@deals_bp.route('/my_deals')
def my_deals():
    current_user = get_current_user()
    if not current_user:
        flash('Войдите, чтобы видеть сделки', 'error')
        return redirect(url_for('auth.login'))

    buying = Transaction.query.filter_by(id_buyer=current_user.id_user)\
        .join(Advertisement)\
        .order_by(Transaction.transaction_date.desc()).all()

    selling = Transaction.query.join(Advertisement)\
        .filter(Advertisement.id_user == current_user.id_user)\
        .order_by(Transaction.transaction_date.desc()).all()

    # Разделение на активные и архив
    buying_active = [t for t in buying if t.delivery_status in DEAL_ACTIVE]
    buying_archive = [t for t in buying if t.delivery_status in DEAL_ARCHIVE]
    selling_active = [t for t in selling if t.delivery_status in DEAL_ACTIVE]
    selling_archive = [t for t in selling if t.delivery_status in DEAL_ARCHIVE]

    return render_template('deals/my_deals.html',
                           buying_active=buying_active,
                           buying_archive=buying_archive,
                           selling_active=selling_active,
                           selling_archive=selling_archive,
                           status_classes=DEAL_STATUS_CLASSES)


# Смена статуса сделки (только участники)
@deals_bp.route('/update_deal_status/<int:transaction_id>', methods=['POST'])
def update_deal_status(transaction_id):
    current_user = get_current_user()
    if not current_user:
        flash('Войдите в аккаунт', 'error')
        return redirect(url_for('auth.login'))

    deal = Transaction.query.get_or_404(transaction_id)
    ad = db.session.get(Advertisement, deal.id_advertisement)

    is_buyer = deal.id_buyer == current_user.id_user
    is_seller = ad.id_user == current_user.id_user
    if not is_buyer and not is_seller:
        flash('Нет доступа к этой сделке', 'error')
        return redirect(url_for('deals.my_deals'))

    new_status = request.form.get('status')
    if new_status not in DEAL_STATUSES:
        flash('Неверный статус', 'error')
        return redirect(url_for('deals.my_deals'))

    # Отмена: сделка удаляется, объявление снова активно
    if new_status == 'Отменено':
        ad.status = AD_ACTIVE
        db.session.delete(deal)
        db.session.commit()
        flash('Сделка отменена. Объявление снова активно.', 'success')

    # Завершение: подтверждает только покупатель
    elif new_status == 'Доставлено':
        if not is_buyer:
            flash('Только покупатель может подтвердить получение', 'error')
            return redirect(url_for('deals.my_deals'))
        deal.delivery_status = 'Доставлено'
        ad.status = AD_SOLD
        db.session.commit()
        flash('Сделка завершена! Спасибо за использование ТрейдБери.', 'success')

    # Обычная смена статуса
    else:
        deal.delivery_status = new_status
        db.session.commit()
        flash(f'Статус обновлён: {new_status}', 'success')

    return redirect(url_for('deals.my_deals'))