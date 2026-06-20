import os
import re

js_path = 'd:/TiecCuoi/frontend/static/script.js'

with open(js_path, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Remove the corrupted addToCart and Chat Widget Logic
# Let's just find where it starts and truncate.
idx = content.find('// Thêm vào giỏ hàng')
if idx == -1:
    idx = content.find('// ThA?m vA o gi??') # or something similar due to corruption
if idx == -1:
    idx = content.find('// Th')

if idx != -1:
    content = content[:idx]

correct_js = '''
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
  const chatHTML = 
    <!-- Nút bấm chat -->
    <div class="chat-widget-btn" id="chat-widget-btn">
      <i class="fa-solid fa-message"></i>
    </div>

    <!-- Khung chat -->
    <div class="chat-box" id="chat-box">
      <div class="chat-header">
        <div class="chat-avatar-wrapper">
          <img src="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150&h=150&fit=crop&crop=faces&q=80" alt="Avatar" class="chat-avatar">
          <div class="chat-online-dot"></div>
        </div>
      </div>
      <div class="chat-info">
        <div class="chat-name">Nguyễn Thu Hương</div>
        <div class="chat-role">Tư vấn viên</div>
      </div>
      <div class="chat-messages">
        <div class="chat-bubble">
          Chào bạn! 😊 Tôi là Thu Hương. Cảm ơn bạn đã ghé thăm Cưới Hạnh Phúc. Bạn cần tư vấn về sảnh tiệc, thực đơn, hay dịch vụ nào không?
        </div>
      </div>
      <div class="chat-input-area">
        <input type="text" placeholder="Nhập tin nhắn...">
        <button class="chat-send-btn"><i class="fa-solid fa-paper-plane"></i></button>
      </div>
    </div>
  ;

  document.body.insertAdjacentHTML('beforeend', chatHTML);

  const chatBtn = document.getElementById('chat-widget-btn');
  const chatBox = document.getElementById('chat-box');

  if (chatBtn && chatBox) {
    chatBtn.addEventListener('click', function() {
      chatBox.classList.toggle('open');
      if(chatBox.classList.contains('open')) {
        chatBtn.innerHTML = '<i class="fa-solid fa-xmark"></i>';
      } else {
        chatBtn.innerHTML = '<i class="fa-solid fa-message"></i>';
      }
    });
  }
});
'''

with open(js_path, 'w', encoding='utf-8') as f:
    f.write(content + correct_js)

print("JS Fixed")
