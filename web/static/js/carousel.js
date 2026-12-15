// Карусели: большая на детальной странице, мини в карточках
let currentMainPhotoIndex = 0;
const mainPhotos = [];

// Сбор URL фото из превью
document.querySelectorAll('.thumbnail').forEach(thumb => {
    mainPhotos.push(thumb.src);
    thumb.addEventListener('click', () => setMainPhoto(parseInt(thumb.dataset.index)));
});

// Главное фото + активное превью
function setMainPhoto(index) {
    if (index < 0 || index >= mainPhotos.length) return;
    currentMainPhotoIndex = index;

    const mainImg = document.getElementById('main-photo');
    if (mainImg) mainImg.src = mainPhotos[index];

    document.querySelectorAll('.thumbnail').forEach((thumb, i) => {
        thumb.classList.toggle('active', i === index);
    });
}

// Стрелки большой карусели
function changeMainPhoto(direction) {
    if (mainPhotos.length === 0) return;
    currentMainPhotoIndex += direction;
    if (currentMainPhotoIndex < 0) currentMainPhotoIndex = mainPhotos.length - 1;
    if (currentMainPhotoIndex >= mainPhotos.length) currentMainPhotoIndex = 0;
    setMainPhoto(currentMainPhotoIndex);
}

// Стрелки мини-карусели
function changeMiniPhoto(button, direction) {
    const card = button.closest('.ad-card');
    const urls = card.querySelectorAll('.photo-urls span');
    const img = card.querySelector('.ad-image');
    if (urls.length === 0) return;

    let index = parseInt(img.dataset.index || '0');
    index += direction;
    if (index < 0) index = urls.length - 1;
    if (index >= urls.length) index = 0;

    img.src = urls[index].dataset.url;
    img.dataset.index = index;
}