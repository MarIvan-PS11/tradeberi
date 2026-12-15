// Чат: отправка, удаление сообщений, удаление чата
const chatData = document.getElementById('chat-data');

if (chatData) {
    const sellerId = parseInt(chatData.dataset.sellerId);
    const adId = parseInt(chatData.dataset.adId);
    const chatForm = document.getElementById('chat-form');
    const messageInput = document.getElementById('message-input');
    const chatMessages = document.getElementById('chat-messages');

    // Новое сообщение в конец списка
    function appendMessage(data) {
        const emptyMsg = chatMessages.querySelector('.chat-empty');
        if (emptyMsg) emptyMsg.remove();

        const row = document.createElement('div');
        row.className = 'message-row message-own';
        row.dataset.msgId = data.id;

        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';
        bubble.textContent = data.text;

        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'btn-delete-msg';
        deleteBtn.dataset.msgId = data.id;
        deleteBtn.title = 'Удалить';
        deleteBtn.textContent = '×';
        bubble.appendChild(deleteBtn);

        const time = document.createElement('span');
        time.className = 'message-time';
        time.textContent = data.time;

        row.appendChild(bubble);
        row.appendChild(time);
        chatMessages.appendChild(row);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Отправка
    chatForm.addEventListener('submit', async e => {
        e.preventDefault();
        const text = messageInput.value.trim();
        if (!text) return;

        try {
            const response = await fetch('/api/send_message', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ seller_id: sellerId, ad_id: adId, text: text })
            });
            if (response.ok) {
                appendMessage(await response.json());
                messageInput.value = '';
            } else {
                const err = await response.json();
                alert('Ошибка: ' + (err.error || 'Неизвестная ошибка'));
            }
        } catch (error) {
            console.error('Ошибка отправки:', error);
            alert('Не удалось отправить сообщение');
        }
    });

    // Удаление сообщения
    chatMessages.addEventListener('click', async e => {
        const btn = e.target.closest('.btn-delete-msg');
        if (!btn) return;
        if (!confirm('Удалить сообщение?')) return;

        try {
            const response = await fetch('/api/delete_message/' + btn.dataset.msgId, { method: 'POST' });
            if (response.ok) {
                const row = btn.closest('.message-row');
                if (row) row.remove();
            } else {
                const err = await response.json();
                alert('Ошибка: ' + (err.error || 'Не удалось удалить'));
            }
        } catch (error) {
            console.error('Ошибка удаления:', error);
        }
    });

    // Удаление чата
    document.getElementById('delete-chat-btn').addEventListener('click', async () => {
        if (!confirm('Удалить весь чат? Это действие необратимо.')) return;

        try {
            const response = await fetch(`/api/delete_chat/${sellerId}/${adId}`, { method: 'POST' });
            if (response.ok) {
                window.location.href = '/my_chats';
            } else {
                const err = await response.json();
                alert('Ошибка: ' + (err.error || 'Не удалось удалить чат'));
            }
        } catch (error) {
            console.error('Ошибка удаления чата:', error);
        }
    });

    // Прокрутка к последнему сообщению
    chatMessages.scrollTop = chatMessages.scrollHeight;
}