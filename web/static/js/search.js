// Подсказки поиска по заголовкам объявлений
const searchInput = document.getElementById('search-input');
const searchBox = document.getElementById('suggestions');

if (searchInput && searchBox) {
    searchInput.addEventListener('input', () => {
        const query = searchInput.value.trim();
        if (query.length < 2) {
            searchBox.style.display = 'none';
            return;
        }

        fetch(`/api/search_suggestions?q=${encodeURIComponent(query)}`)
            .then(r => r.json())
            .then(titles => {
                if (!titles.length) {
                    searchBox.style.display = 'none';
                    return;
                }

                searchBox.innerHTML = '';
                titles.forEach(title => {
                    const item = document.createElement('div');
                    item.className = 'suggestion-item';
                    item.textContent = title;
                    // mousedown срабатывает до потери фокуса
                    item.addEventListener('mousedown', () => {
                        searchInput.value = title;
                        searchBox.style.display = 'none';
                    });
                    searchBox.appendChild(item);
                });
                searchBox.style.display = 'block';
            });
    });

    // Клик вне списка скрывает его
    document.addEventListener('click', e => {
        if (!searchBox.contains(e.target) && e.target !== searchInput) {
            searchBox.style.display = 'none';
        }
    });
}