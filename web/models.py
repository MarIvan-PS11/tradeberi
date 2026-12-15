from datetime import datetime
from extensions import db


# Категория
class Category(db.Model):
    __tablename__ = 'Categories'

    id_category = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    id_parent_category = db.Column(db.Integer, db.ForeignKey('Categories.id_category', ondelete='CASCADE'))

    subcategories = db.relationship('Category', backref=db.backref('parent', remote_side=[id_category]), lazy='dynamic')
    advertisements = db.relationship('Advertisement', backref='category', lazy='dynamic')


# Пользователь
class User(db.Model):
    __tablename__ = 'Users'

    id_user = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)
    rating = db.Column(db.Numeric(3, 2), default=0.00)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

    advertisements = db.relationship('Advertisement', backref='seller', lazy='dynamic')
    sent_messages = db.relationship('Message', foreign_keys='Message.id_sender', backref='sender', lazy='dynamic')
    received_messages = db.relationship('Message', foreign_keys='Message.id_receiver', backref='receiver', lazy='dynamic')
    favorites = db.relationship('Favorite', backref='user', lazy='dynamic')
    reviews_authored = db.relationship('Review', foreign_keys='Review.id_author', backref='author', lazy='dynamic')


# Объявление
class Advertisement(db.Model):
    __tablename__ = 'Advertisements'

    id_advertisement = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    publication_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Integer, nullable=False, default=1)
    id_user = db.Column(db.Integer, db.ForeignKey('Users.id_user', ondelete='CASCADE'), nullable=False)
    id_category = db.Column(db.Integer, db.ForeignKey('Categories.id_category', ondelete='RESTRICT'), nullable=False)

    photos = db.relationship('Photo', backref='advertisement', lazy='dynamic', cascade='all, delete-orphan')
    messages = db.relationship('Message', backref='advertisement', lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='advertisement', lazy='dynamic', cascade='all, delete-orphan')
    favorites = db.relationship('Favorite', backref='advertisement', lazy='dynamic', cascade='all, delete-orphan')
    transaction = db.relationship('Transaction', backref='advertisement', uselist=False, cascade='all, delete-orphan')


# Фото объявления
class Photo(db.Model):
    __tablename__ = 'Photos'

    id_photo = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_advertisement = db.Column(db.Integer, db.ForeignKey('Advertisements.id_advertisement', ondelete='CASCADE'), nullable=False)
    photo_path = db.Column(db.String(255), nullable=False)


# Сообщение
class Message(db.Model):
    __tablename__ = 'Messages'

    id_message = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_sender = db.Column(db.Integer, db.ForeignKey('Users.id_user', ondelete='CASCADE'), nullable=False)
    id_receiver = db.Column(db.Integer, db.ForeignKey('Users.id_user', ondelete='CASCADE'), nullable=False)
    id_advertisement = db.Column(db.Integer, db.ForeignKey('Advertisements.id_advertisement', ondelete='CASCADE'), nullable=False)
    message_text = db.Column(db.Text, nullable=False)
    sent_date = db.Column(db.DateTime, default=datetime.utcnow)


# Избранное
class Favorite(db.Model):
    __tablename__ = 'Favorites'

    id_favorite = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_user = db.Column(db.Integer, db.ForeignKey('Users.id_user', ondelete='CASCADE'), nullable=False)
    id_advertisement = db.Column(db.Integer, db.ForeignKey('Advertisements.id_advertisement', ondelete='CASCADE'), nullable=False)
    added_date = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('id_user', 'id_advertisement', name='unique_user_adv'),
    )


# Отзыв
class Review(db.Model):
    __tablename__ = 'Reviews'

    id_review = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_author = db.Column(db.Integer, db.ForeignKey('Users.id_user', ondelete='CASCADE'), nullable=False)
    id_advertisement = db.Column(db.Integer, db.ForeignKey('Advertisements.id_advertisement', ondelete='CASCADE'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    review_text = db.Column(db.Text)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)


# Сделка
class Transaction(db.Model):
    __tablename__ = 'Transactions'

    id_transaction = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_advertisement = db.Column(db.Integer, db.ForeignKey('Advertisements.id_advertisement', ondelete='CASCADE'), unique=True, nullable=False)
    id_buyer = db.Column(db.Integer, db.ForeignKey('Users.id_user', ondelete='CASCADE'), nullable=False)
    delivery_status = db.Column(db.Enum('Оформлено', 'В пути', 'Доставлено', 'Отменено'), default='Оформлено')
    payment_method = db.Column(db.String(50), nullable=False)
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)

    buyer = db.relationship('User', backref='transactions')