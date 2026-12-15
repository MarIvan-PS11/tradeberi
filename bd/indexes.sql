USE avito_analog_db;

-- Главная: фильтр по статусу + сортировка по дате
CREATE INDEX idx_ads_status_date ON Advertisements (status, publication_date);
-- Главная: фильтр по статусу + сортировка по цене
CREATE INDEX idx_ads_status_price ON Advertisements (status, price);
-- Главная: фильтр по статусу + категории
CREATE INDEX idx_ads_status_category ON Advertisements (status, id_category);
-- Поиск по заголовку (префиксный LIKE)
CREATE INDEX idx_ads_title ON Advertisements (title);

-- Вход по логину
CREATE INDEX idx_users_username ON Users (username);

-- Чат: переписка и список чатов с сортировкой по дате
CREATE INDEX idx_msg_sender_date ON Messages (id_sender, sent_date);
CREATE INDEX idx_msg_receiver_date ON Messages (id_receiver, sent_date);

-- Избранное: список пользователя по дате добавления
CREATE INDEX idx_fav_user_date ON Favorites (id_user, added_date);

-- Сделки: фильтр по статусу
CREATE INDEX idx_trx_status ON Transactions (delivery_status);

-- Отзывы: средний рейтинг по объявлению (покрывающий индекс)
CREATE INDEX idx_rev_ad_score ON Reviews (id_advertisement, score);