import os
import re

frontend_dir = 'd:/TiecCuoi/frontend/templates'

header_search = r'''        <div>\s*<i class="fa-solid fa-cart-shopping"></i>\s*<span>Giỏ hàng</span>\s*<span style="background: red; color: white; border-radius: 50%; padding: 2px 6px; font-size: 10px; margin-left: -5px; margin-top: -10px;">2</span>\s*</div>'''

header_replace = r'''        <a href="{{ url_for('cart_page') }}" style="text-decoration: none; color: inherit;">
          <div>
            <i class="fa-solid fa-cart-shopping"></i>
            <span>Giỏ hàng</span>
            <span id="cart-count-badge" style="background: red; color: white; border-radius: 50%; padding: 2px 6px; font-size: 10px; margin-left: -5px; margin-top: -10px;">{{ cart_count }}</span>
          </div>
        </a>'''

files_to_update = ['index.html', 'restaurants.html', 'dresses_suits.html', 'decor.html', 'media.html', 'rituals.html', 'personnel.html', 'invitations.html', 'food.html']

for filename in files_to_update:
    path = os.path.join(frontend_dir, filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        content = re.sub(header_search, header_replace, content)
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated header in {filename}")
