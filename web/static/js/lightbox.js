// Лайтбокс: просмотр фото на весь экран
let lightboxPhotos = [];
let lightboxCurrentIndex = 0;

// Открытие: собираем фото из карточки или детальной страницы
function openLightbox(imgElement) {
    const lightbox = document.getElementById('lightbox');
    const lightboxImg = document.getElementById('lightbox-img');
    if (!lightbox || !lightboxImg) return;

    const context = imgElement.closest('.ad-card') || imgElement.closest('.detail-left');
    lightboxPhotos = [];

    if (context) {
        // В карточке все фото хранятся в скрытом списке
        const urlSpans = context.querySelectorAll('.photo-urls span');
        if (urlSpans.length) {
            urlSpans.forEach(span => lightboxPhotos.push(span.dataset.url));
        } else {
            context.querySelectorAll('.ad-image, .carousel-main-image img, .thumbnail').forEach(img => {
                if (img.src && !lightboxPhotos.includes(img.src)) lightboxPhotos.push(img.src);
            });
        }
        lightboxCurrentIndex = lightboxPhotos.indexOf(imgElement.src);
        if (lightboxCurrentIndex === -1) lightboxCurrentIndex = parseInt(imgElement.dataset.index || '0');
    } else {
        lightboxPhotos = [imgElement.src];
        lightboxCurrentIndex = 0;
    }

    lightboxImg.src = lightboxPhotos[lightboxCurrentIndex];
    lightbox.style.display = 'flex';
    document.body.style.overflow = 'hidden';
}

// Закрытие
function closeLightbox() {
    const lightbox = document.getElementById('lightbox');
    if (lightbox) {
        lightbox.style.display = 'none';
        document.body.style.overflow = '';
    }
}

// Стрелки лайтбокса
function changeLightboxPhoto(direction) {
    if (lightboxPhotos.length === 0) return;
    lightboxCurrentIndex += direction;
    if (lightboxCurrentIndex < 0) lightboxCurrentIndex = lightboxPhotos.length - 1;
    if (lightboxCurrentIndex >= lightboxPhotos.length) lightboxCurrentIndex = 0;

    const lightboxImg = document.getElementById('lightbox-img');
    if (lightboxImg) lightboxImg.src = lightboxPhotos[lightboxCurrentIndex];
}

// Клавиатура
document.addEventListener('keydown', e => {
    const lightbox = document.getElementById('lightbox');
    if (!lightbox || lightbox.style.display !== 'flex') return;

    if (e.key === 'Escape') closeLightbox();
    else if (e.key === 'ArrowLeft') changeLightboxPhoto(-1);
    else if (e.key === 'ArrowRight') changeLightboxPhoto(1);
});

// Клик по тёмному фону закрывает
document.addEventListener('click', e => {
    const lightbox = document.getElementById('lightbox');
    if (lightbox && lightbox.style.display === 'flex' && e.target === lightbox) {
        closeLightbox();
    }
});