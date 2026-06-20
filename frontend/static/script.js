// Countdown Timer logic for the Flash Sale
document.addEventListener('DOMContentLoaded', () => {
  const countdownEl = document.getElementById('countdown');
  
  // Set initial time: 1 hour, 32 minutes, 1 second
  let hours = 1;
  let minutes = 32;
  let seconds = 1;

  const updateDisplay = () => {
    const h = hours.toString().padStart(2, '0');
    const m = minutes.toString().padStart(2, '0');
    const s = seconds.toString().padStart(2, '0');
    countdownEl.textContent = `${h} : ${m} : ${s}`;
  };

  const timer = setInterval(() => {
    if (seconds > 0) {
      seconds--;
    } else {
      if (minutes > 0) {
        minutes--;
        seconds = 59;
      } else {
        if (hours > 0) {
          hours--;
          minutes = 59;
          seconds = 59;
        } else {
          clearInterval(timer);
        }
      }
    }
    updateDisplay();
  }, 1000);

  // Initialize
  updateDisplay();
});


// Thêm vào giỏ hàng
function addToCart(name, price, category) {
  fetch('/add_to_cart', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      name: name,
      price: price,
      category: category
    })
  })
  .then(response => response.json())
  .then(data => {
    if (data.status === 'success') {
      const badge = document.getElementById('cart-count-badge');
      if (badge) {
        badge.innerText = data.cart_count;
        badge.style.transform = 'scale(1.5)';
        setTimeout(() => { badge.style.transform = 'scale(1)'; }, 200);
      }
      alert('Đã thêm "' + name + '" vào giỏ hàng!');
    } else {
      alert('Có lỗi xảy ra: ' + data.message);
    }
  })
  .catch((error) => {
    console.error('Error:', error);
    alert('Không thể thêm vào giỏ hàng. Vui lòng thử lại.');
  });
}

// Chat Widget Logic
document.addEventListener('DOMContentLoaded', function() {
  const chatHTML = `
    <!-- Nút bấm chat -->
    <div class="chat-widget-btn" id="chat-widget-btn">
      <i class="fa-solid fa-message"></i>
    </div>

    <!-- Khung chat -->
    <div class="chat-box" id="chat-box">
      <div class="chat-header">
        <div class="chat-avatar-wrapper">
          <img src="https://ui-avatars.com/api/?name=TGTC&background=c2a358&color=fff" alt="Logo" class="chat-avatar">
          <div class="chat-online-dot"></div>
        </div>
      </div>
      <div class="chat-info">
        <div class="chat-name">Thế Giới Tiệc Cưới</div>
        <div class="chat-role">Hỗ trợ trực tuyến</div>
      </div>
      <div class="chat-messages" id="chat-messages-container">
        <div class="chat-bubble">Chào bạn! Thế Giới Tiệc Cưới có thể giúp gì cho bạn?</div>
      </div>
      <div class="chat-input-area">
        <input type="text" placeholder="Nhập tin nhắn...">
        <button class="chat-send-btn"><i class="fa-solid fa-paper-plane"></i></button>
      </div>
    </div>
  `;

  document.body.insertAdjacentHTML('beforeend', chatHTML);

  const chatBtn = document.getElementById('chat-widget-btn');
  const chatBox = document.getElementById('chat-box');

  if (chatBtn && chatBox) {
    function loadChatHistory() {
      fetch('/api/chat/messages')
        .then(res => res.json())
        .then(data => {
          messagesContainer.innerHTML = '<div class="chat-bubble">Chào bạn! Cưới Hạnh Phúc có thể giúp gì cho bạn?</div>';
          data.messages.forEach(msg => {
            const bubble = document.createElement('div');
            bubble.className = 'chat-bubble ' + (msg.sender === 'customer' ? 'user-bubble' : '');
            if (msg.sender === 'customer') {
              bubble.style.background = '#c2a358';
              bubble.style.color = '#fff';
              bubble.style.alignSelf = 'flex-end';
              bubble.style.borderBottomRightRadius = '0';
              bubble.style.borderBottomLeftRadius = '15px';
            }
            bubble.textContent = msg.content;
            messagesContainer.appendChild(bubble);
          });
          messagesContainer.scrollTop = messagesContainer.scrollHeight;
        })
        .catch(err => console.error(err));
    }

    chatBtn.addEventListener('click', function() {
      chatBox.classList.toggle('open');
      if(chatBox.classList.contains('open')) {
        chatBtn.innerHTML = '<i class="fa-solid fa-xmark"></i>';
        loadChatHistory();
      } else {
        chatBtn.innerHTML = '<i class="fa-solid fa-message"></i>';
      }
    });

    // Xử lý gửi tin nhắn
    const sendBtn = chatBox.querySelector('.chat-send-btn');
    const inputField = chatBox.querySelector('input');
    const messagesContainer = chatBox.querySelector('.chat-messages');

    function sendMessage() {
      const text = inputField.value.trim();
      if (!text) return;

      // Thêm tin nhắn vào giao diện người dùng
      const userBubble = document.createElement('div');
      userBubble.className = 'chat-bubble user-bubble';
      userBubble.style.background = '#c2a358';
      userBubble.style.color = '#fff';
      userBubble.style.alignSelf = 'flex-end';
      userBubble.style.borderBottomRightRadius = '0';
      userBubble.style.borderBottomLeftRadius = '15px';
      userBubble.textContent = text;
      messagesContainer.appendChild(userBubble);
      messagesContainer.scrollTop = messagesContainer.scrollHeight;

      // Xóa input
      inputField.value = '';

      // Gửi lên server
      fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ content: text })
      })
      .then(res => res.json())
      .then(data => {
        if(data.status !== 'success') {
          console.error('Error sending message');
        }
      })
      .catch(err => console.error(err));
    }

    sendBtn.addEventListener('click', sendMessage);
    inputField.addEventListener('keypress', function(e) {
      if (e.key === 'Enter') {
        sendMessage();
      }
    });
  }
});
