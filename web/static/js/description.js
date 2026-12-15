// Сворачивание длинного описания
const descContent = document.getElementById('description-content');
const btnToggle = document.getElementById('btn-toggle-desc');

if (descContent && btnToggle) {
    const isTruncated = descContent.scrollHeight > descContent.clientHeight;
    if (isTruncated) {
        descContent.classList.add('truncated');
        btnToggle.style.display = 'block';
    } else {
        descContent.style.maxHeight = 'none';
        descContent.style.overflow = 'visible';
    }

    btnToggle.addEventListener('click', () => {
        descContent.classList.toggle('expanded');
        if (descContent.classList.contains('expanded')) {
            btnToggle.textContent = 'Свернуть';
        } else {
            btnToggle.textContent = 'Показать полностью';
            descContent.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
    });
}