import os
import re

frontend_dir = 'd:/TiecCuoi/frontend/templates'

pages = {
    'restaurants.html': {'name': 'r.name', 'price': 'r.price', 'category': 'Nhà hàng'},
    'decor.html': {'name': 'd.name', 'price': 'd.price', 'category': 'Trang trí'},
    'media.html': {'name': 'm.name', 'price': 'm.price', 'category': 'Chụp ảnh/Quay phim'},
    'rituals.html': {'name': 'r.name', 'price': 'r.price', 'category': 'Nghi thức lễ'},
    'personnel.html': {'name': 'p.name', 'price': 'p.price', 'category': 'Nhân sự'},
    'invitations.html': {'name': 'i.name', 'price': 'i.price', 'category': 'Thiệp cưới'},
    'food.html': {'name': 'f.name', 'price': 'f.price', 'category': 'Đồ ăn'}
}

# For simple pages (one type of card)
for filename, info in pages.items():
    path = os.path.join(frontend_dir, filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        button_html = f'''<button class="btn-gold" style="width: 100%; margin-top: 15px;" onclick="addToCart('{{{{ {info['name']} }}}}', '{{{{ {info['price']} }}}}', '{info['category']}')"><i class="fa-solid fa-cart-plus"></i> Thêm vào giỏ</button>\n        </div>\n      </div>\n      {{% endfor %}}'''
        
        # Replace the closing div of the card-content and the closing div of the card
        content = re.sub(r'        </div>\n      </div>\n      {% endfor %}', button_html, content)
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Added buttons to {filename}")

# For dresses_suits.html (multiple types)
path = os.path.join(frontend_dir, 'dresses_suits.html')
if os.path.exists(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    content = re.sub(r'(<p class="price"><i class="fa-solid fa-tag"></i> Giá \(thuê\): {{ d.price }} / VNĐ</p>\n        </div>\n      </div>)', 
                     r'<p class="price"><i class="fa-solid fa-tag"></i> Giá (thuê): {{ d.price }} / VNĐ</p>\n          <button class="btn-gold" style="width: 100%; margin-top: 15px;" onclick="addToCart(\'{{ d.name }}\', \'{{ d.price }}\', \'Váy cưới\')"><i class="fa-solid fa-cart-plus"></i> Thêm vào giỏ</button>\n        </div>\n      </div>', content)
                     
    content = re.sub(r'(<p class="price"><i class="fa-solid fa-tag"></i> Giá \(thuê\): {{ s.price }} / VNĐ</p>\n        </div>\n      </div>)', 
                     r'<p class="price"><i class="fa-solid fa-tag"></i> Giá (thuê): {{ s.price }} / VNĐ</p>\n          <button class="btn-gold" style="width: 100%; margin-top: 15px;" onclick="addToCart(\'{{ s.name }}\', \'{{ s.price }}\', \'Vét cưới\')"><i class="fa-solid fa-cart-plus"></i> Thêm vào giỏ</button>\n        </div>\n      </div>', content)
                     
    content = re.sub(r'(<p class="price"><i class="fa-solid fa-tag"></i> Giá \(thuê/mua\): {{ a.price }} / VNĐ</p>\n        </div>\n      </div>)', 
                     r'<p class="price"><i class="fa-solid fa-tag"></i> Giá (thuê/mua): {{ a.price }} / VNĐ</p>\n          <button class="btn-gold" style="width: 100%; margin-top: 15px;" onclick="addToCart(\'{{ a.name }}\', \'{{ a.price }}\', \'Phụ kiện\')"><i class="fa-solid fa-cart-plus"></i> Thêm vào giỏ</button>\n        </div>\n      </div>', content)
                     
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Added buttons to dresses_suits.html")
