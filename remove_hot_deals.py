import os
import re

frontend_dir = 'd:/TiecCuoi/frontend/templates'
files_to_update = ['restaurants.html', 'dresses_suits.html', 'decor.html', 'media.html', 'rituals.html', 'personnel.html', 'invitations.html', 'food.html', 'cart.html']

for filename in files_to_update:
    path = os.path.join(frontend_dir, filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Search for the exact li tag or variations of it
        content = re.sub(r'\s*<li><i class="fa-solid fa-fire"></i>Ưu đãi<br>Hot</li>', '', content)
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Removed hot deals from {filename}")
