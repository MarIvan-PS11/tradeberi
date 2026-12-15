// Автодополнение города при регистрации
const cityInput = document.getElementById('city-input');
const cityBox = document.getElementById('city-suggestions');

if (cityInput && cityBox) {
    cityInput.addEventListener('input', () => {
        const query = cityInput.value.trim();
        if (query.length < 2) {
            cityBox.style.display = 'none';
            return;
        }

        fetch(`/api/city_suggestions?q=${encodeURIComponent(query)}`)
            .then(r => r.json())
            .then(cities => {
                if (!cities.length) {
                    cityBox.style.display = 'none';
                    return;
                }

                cityBox.innerHTML = '';
                cities.forEach(city => {
                    const item = document.createElement('div');
                    item.className = 'suggestion-item';
                    item.textContent = city;
                    item.addEventListener('mousedown', () => {
                        cityInput.value = city;
                        cityBox.style.display = 'none';
                    });
                    cityBox.appendChild(item);
                });
                cityBox.style.display = 'block';
            });
    });

    // Клик вне списка скрывает его
    document.addEventListener('click', e => {
        if (!cityBox.contains(e.target) && e.target !== cityInput) {
            cityBox.style.display = 'none';
        }
    });
}