import os
import sqlite3

from flask import Flask, render_template, request, flash, redirect, url_for, session, jsonify
from werkzeug.utils import secure_filename
import json

# Define the paths for the frontend directory
backend_dir = os.path.dirname(os.path.abspath(__file__))
frontend_dir = os.path.join(backend_dir, '..', 'frontend')
template_dir = os.path.join(frontend_dir, 'templates')
static_dir = os.path.join(frontend_dir, 'static')

# Initialize Flask app pointing to the frontend folder
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = 'super_secret_wedding_key'
app.config['UPLOAD_FOLDER'] = os.path.join(static_dir, 'uploads')

def get_db_connection():
    db_path = os.path.join(backend_dir, 'users.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            user_id INTEGER PRIMARY KEY,
            fullname TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            address TEXT,
            dob TEXT,
            start_date TEXT,
            position TEXT,
            avatar TEXT,
            rating INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            user_id INTEGER PRIMARY KEY,
            fullname TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            address TEXT,
            wedding_date_expected TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS partners (
            user_id INTEGER PRIMARY KEY,
            company_name TEXT NOT NULL,
            contact_person TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            business_type TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    # Create invoices table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_code TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL,
            total_amount INTEGER NOT NULL,
            date TEXT NOT NULL
        )
    ''')

    try:
        conn.execute('ALTER TABLE invoices ADD COLUMN items_json TEXT')
    except sqlite3.OperationalError:
        pass

    # Create bookings table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            wedding_date TEXT NOT NULL,
            guest_count INTEGER NOT NULL,
            note TEXT,
            status TEXT DEFAULT 'Đang chờ',
            created_at TEXT NOT NULL
        )
    ''')

    admin = conn.execute('SELECT * FROM users WHERE username = ?', ('admin',)).fetchone()
    if not admin:
        cursor = conn.execute('INSERT INTO users (username, password, role, status) VALUES (?, ?, ?, ?)', ('admin', '123', 'Admin', 'active'))
        conn.execute('INSERT INTO employees (user_id, fullname, position) VALUES (?, ?, ?)', (cursor.lastrowid, 'Super Admin', 'Quản trị viên'))
        
    manager = conn.execute('SELECT * FROM users WHERE username = ?', ('manager1',)).fetchone()
    if not manager:
        cursor = conn.execute('INSERT INTO users (username, password, role, status) VALUES (?, ?, ?, ?)', ('manager1', '123', 'Manager', 'active'))
        conn.execute('INSERT INTO employees (user_id, fullname, position) VALUES (?, ?, ?)', (cursor.lastrowid, 'Quản lý Hệ thống', 'Quản lý'))
        
    conn.commit()
    conn.close()

init_db()


# In-memory storage for mocked database
restaurants = []
dresses = []
suits = []
accessories = []
decorations = []
media_services = []
rituals = []
personnel = []
invitations = []
foods = []
handbook_content = "Nội dung cẩm nang cưới chưa được cập nhật."

import uuid
customer_messages = []

order_incidents = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/restaurants')
def restaurants_page():
    return render_template('restaurants.html', restaurants=restaurants)

@app.route('/dresses_suits')
def dresses_suits_page():
    return render_template('dresses_suits.html', dresses=dresses, suits=suits, accessories=accessories)

@app.route('/decor')
def decor_page():
    return render_template('decor.html', decorations=decorations)

@app.route('/media')
def media_page():
    return render_template('media.html', media_services=media_services)

@app.route('/rituals')
def rituals_page():
    return render_template('rituals.html', rituals=rituals)

@app.route('/personnel')
def personnel_page():
    return render_template('personnel.html', personnel=personnel)

@app.route('/handbook')
def handbook_page():
    return render_template('handbook.html', handbook_content=handbook_content)

@app.route('/invitations')
def invitations_page():
    return render_template('invitations.html', invitations=invitations)

@app.route('/food')
def food_page():
    return render_template('food.html', foods=foods)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db_connection()
        user = conn.execute('''
            SELECT u.*, 
                   COALESCE(e.fullname, c.fullname, p.company_name, '') as fullname
            FROM users u
            LEFT JOIN employees e ON u.id = e.user_id
            LEFT JOIN customers c ON u.id = c.user_id
            LEFT JOIN partners p ON u.id = p.user_id
            WHERE u.username = ?
        ''', (username,)).fetchone()
        conn.close()
        
        if user:
            if user['password'] == password:
                if user['status'] == 'locked':
                    flash('Tài khoản của bạn đã bị khóa!', 'error')
                    return redirect(url_for('login'))
                
                session['user_name'] = user['fullname']
                session['role'] = user['role']
                
                flash('Đăng nhập thành công!', 'success')
                if user['role'] == 'Admin':
                    return redirect(url_for('admin_dashboard'))
                elif user['role'] == 'Partner':
                    return redirect(url_for('partner'))
                elif user['role'] == 'Employee':
                    return redirect(url_for('employee_dashboard'))
                elif user['role'] == 'Manager':
                    return redirect(url_for('manager_dashboard'))
                else:
                    return redirect(url_for('index'))
            else:
                flash('Mật khẩu không đúng!', 'error')
        else:
            flash('Tài khoản không tồn tại!', 'error')
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_name', None)
    flash('Đã đăng xuất thành công.', 'success')
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        fullname = request.form.get('fullname')
        password = request.form.get('password', '123456')
        if username and fullname:
            conn = get_db_connection()
            existing = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            if existing:
                flash('Tài khoản đã tồn tại!', 'error')
            else:
                cursor = conn.execute('INSERT INTO users (username, password, role, status) VALUES (?, ?, ?, ?)',
                             (username, password, 'Customer', 'active'))
                user_id = cursor.lastrowid
                conn.execute('INSERT INTO customers (user_id, fullname) VALUES (?, ?)', (user_id, fullname))
                conn.commit()
                flash('Đăng ký tài khoản thành công! Vui lòng đăng nhập.', 'success')
            conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        # Mock sending email logic
        flash(f'Đã gửi thông báo đặt lại mật khẩu đến {email}. Vui lòng kiểm tra hộp thư của bạn.', 'success')
        return redirect(url_for('login'))
    return render_template('forgot-password.html')

@app.context_processor
def inject_cart():
    cart = session.get('cart', {})
    cart_count = sum(item['quantity'] for item in cart.values())
    return dict(cart_count=cart_count)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    data = request.json
    name = data.get('name')
    price = data.get('price')
    category = data.get('category')
    
    if not name or not price:
        return {'status': 'error', 'message': 'Missing data'}, 400
        
    # Standardize price to int
    try:
        clean_price = int(price.replace('.', '').replace(',', '').replace('đ', '').replace('VNĐ', '').strip())
    except:
        clean_price = 0

    cart = session.get('cart', {})
    item_id = f"{category}_{name}"
    
    if item_id in cart:
        cart[item_id]['quantity'] += 1
    else:
        cart[item_id] = {
            'name': name,
            'price': clean_price,
            'category': category,
            'quantity': 1,
            'original_price_str': price
        }
        
    session['cart'] = cart
    session.modified = True
    
    cart_count = sum(item['quantity'] for item in cart.values())
    return {'status': 'success', 'cart_count': cart_count}

@app.route('/cart')
def cart_page():
    cart = session.get('cart', {})
    total_price = sum(item['price'] * item['quantity'] for item in cart.values())
    formatted_total = "{:,.0f}".format(total_price).replace(',', '.') + ' VNĐ'
    
    pending_order = session.get('pending_order')
    if pending_order:
        # Sync status with order_incidents
        for inc in order_incidents:
            if inc['order_code'] == pending_order['order_code']:
                pending_order['status'] = inc['status']
                session['pending_order'] = pending_order
                session.modified = True
                break
                
    return render_template('cart.html', cart_items=cart.values(), total_price=formatted_total, pending_order=pending_order)

@app.route('/cart_to_review')
def cart_to_review():
    cart = session.get('cart', {})
    if not cart:
        flash('Giỏ hàng của bạn đang trống!', 'error')
        return redirect(url_for('cart_page'))
        
    items = list(cart.values())
    
    phone = "Chưa cung cấp"
    for item in items:
        if item.get('details') and item['details'].get('phone'):
            phone = item['details']['phone']
            break
            
    description = phone
    
    total_price = sum(item['price'] * item['quantity'] for item in items)
    current_date = datetime.now().strftime("%d/%m/%Y %H:%M")
    
    new_id = len(order_incidents) + 101
    import random
    order_code = f"DH-{random.randint(1000, 9999)}"
    
    order_incidents.append({
        'id': new_id,
        'order_code': order_code,
        'description': description,
        'status': 'pending',
        'items': items,
        'total_price': total_price,
        'date': current_date
    })
    
    session['pending_order'] = {
        'order_code': order_code,
        'items': items,
        'total_price': "{:,.0f}".format(total_price).replace(',', '.') + ' VNĐ',
        'date': current_date,
        'status': 'pending'
    }
    
    session['cart'] = {}
    session.modified = True
    flash('Đã gửi giỏ hàng tới nhân viên xét duyệt!', 'success')
    return redirect(url_for('cart_page'))

@app.route('/api/incident/update', methods=['POST'])
def update_incident():
    data = request.json
    order_code = data.get('order_code')
    new_status = data.get('status')
    
    for inc in order_incidents:
        if inc['order_code'] == order_code:
            inc['status'] = new_status
            return jsonify({'status': 'success'})
            
    return jsonify({'status': 'error', 'message': 'Incident not found'}), 404

@app.route('/api/checkout_pending', methods=['POST'])
def checkout_pending():
    pending_order = session.get('pending_order')
    if not pending_order or pending_order.get('status') != 'approved':
        return jsonify({'status': 'error', 'message': 'Không tìm thấy đơn hàng hợp lệ.'}), 400
        
    data = request.json
    customer_name = data.get('name')
    customer_phone = data.get('phone')
    customer_email = data.get('email')
    
    conn = get_db_connection()
    try:
        current_date = datetime.now().strftime("%d/%m/%Y %H:%M")
        invoice_code = pending_order.get('order_code', f"HD-{datetime.now().strftime('%M%S')}")
        conn.execute('''
            INSERT INTO invoices (invoice_code, customer_name, phone, email, total_amount, date, items_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            invoice_code,
            customer_name, 
            customer_phone, 
            customer_email, 
            int(float(pending_order['total_price'].replace(' VNĐ', '').replace('.', '').replace(',', ''))),
            current_date,
            json.dumps(pending_order['items'], ensure_ascii=False)
        ))
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500
        
    conn.close()
    session.pop('pending_order', None)
    session.modified = True
    
    return jsonify({'status': 'success'})

@app.route('/checkout')
def checkout_page():
    cart = session.get('cart', {})
    if not cart:
        flash('Giỏ hàng của bạn đang trống!', 'error')
        return redirect(url_for('cart_page'))
    
    total_price = sum(item['price'] * item['quantity'] for item in cart.values())
    formatted_total = "{:,.0f}".format(total_price).replace(',', '.') + ' VNĐ'
    
    return render_template('checkout.html', total_price=formatted_total, raw_total=total_price)

import random
from datetime import datetime

@app.route('/api/checkout', methods=['POST'])
def process_checkout():
    data = request.json
    customer_name = data.get('fullname')
    phone = data.get('phone')
    email = data.get('email')
    
    if not customer_name or not phone:
        return {'status': 'error', 'message': 'Thiếu thông tin bắt buộc'}
        
    cart = session.get('cart', {})
    if not cart:
        return {'status': 'error', 'message': 'Giỏ hàng trống'}
        
    total_amount = sum(item['price'] * item['quantity'] for item in cart.values())
    invoice_code = f"HD-{random.randint(1000, 9999)}"
    current_date = datetime.now().strftime("%d/%m/%Y")
    import json
    items_list = list(cart.values())
    items_json = json.dumps(items_list, ensure_ascii=False)
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO invoices (invoice_code, customer_name, phone, email, total_amount, date, items_json) VALUES (?, ?, ?, ?, ?, ?, ?)',
                     (invoice_code, customer_name, phone, email, total_amount, current_date, items_json))
                     
        for item in cart.values():
            if item.get('category') == 'Lịch hẹn':
                details = item.get('details', {})
                b_name = details.get('customer_name', customer_name)
                b_phone = details.get('phone', phone)
                b_date = details.get('wedding_date', '')
                b_guests = details.get('guest_count', 0)
                b_note = details.get('note', '')
                
                conn.execute('INSERT INTO bookings (customer_name, phone, wedding_date, guest_count, note, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
                             (b_name, b_phone, b_date, b_guests, b_note, 'Đang chờ', current_date))
        
        conn.commit()
        success = True
    except Exception as e:
        success = False
        print(e)
    finally:
        conn.close()
        
    if success:
        session['cart'] = {}
        session.modified = True
        return {'status': 'success', 'invoice_code': invoice_code}
    else:
        return {'status': 'error', 'message': 'Lỗi hệ thống'}

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    if request.method == 'POST':
        customer_name = request.form.get('customer_name')
        phone = request.form.get('phone')
        wedding_date = request.form.get('wedding_date')
        guest_count = request.form.get('guest_count')
        note = request.form.get('note', '')
        
        if not customer_name or not phone or not wedding_date or not guest_count:
            flash('Vui lòng điền đầy đủ thông tin bắt buộc.', 'error')
            return redirect(url_for('booking'))
            
        cart = session.get('cart', {})
        booking_id = f"booking_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        cart[booking_id] = {
            'name': f'Lịch hẹn cưới: {customer_name}',
            'category': 'Lịch hẹn',
            'price': 0,
            'original_price_str': 'Miễn phí',
            'quantity': 1,
            'image': '',
            'details': {
                'customer_name': customer_name,
                'phone': phone,
                'wedding_date': wedding_date,
                'guest_count': guest_count,
                'note': note
            }
        }
        session['cart'] = cart
        session.modified = True
        
        flash('Đã thêm yêu cầu đặt lịch vào giỏ hàng!', 'success')
        return redirect(url_for('cart_page'))
        
    cart = session.get('cart', {})
    cart_count = sum(item['quantity'] for item in cart.values())
    return render_template('booking.html', cart_count=cart_count)

@app.route('/partner')
def partner():
    return render_template('partner.html', restaurants=restaurants, dresses=dresses, suits=suits, accessories=accessories, decorations=decorations, media_services=media_services, rituals=rituals, personnel=personnel, handbook_content=handbook_content, invitations=invitations, foods=foods)

@app.route('/partner/add_restaurant', methods=['POST'])
def add_restaurant():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        # Get other form fields
        name = request.form.get('name')
        address = request.form.get('address')
        capacity = request.form.get('capacity')
        area = request.form.get('area')
        price = request.form.get('price')
        
        # Save to memory
        restaurants.append({
            'image': filename,
            'name': name,
            'address': address,
            'capacity': capacity,
            'area': area,
            'price': price
        })
        
        flash(f'Đã thêm nhà hàng "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='restaurant'))

@app.route('/partner/add_dress', methods=['POST'])
def add_dress():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        name = request.form.get('name')
        brand = request.form.get('brand')
        color = request.form.get('color')
        material = request.form.get('material')
        price = request.form.get('price')
        offer = request.form.get('offer')
        
        dresses.append({
            'image': filename,
            'name': name,
            'brand': brand,
            'color': color,
            'material': material,
            'price': price,
            'offer': offer
        })
        
        flash(f'Đã thêm váy cưới "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='dress'))

@app.route('/partner/add_suit', methods=['POST'])
def add_suit():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        name = request.form.get('name')
        brand = request.form.get('brand')
        color = request.form.get('color')
        material = request.form.get('material')
        price = request.form.get('price')
        offer = request.form.get('offer')
        
        suits.append({
            'image': filename,
            'name': name,
            'brand': brand,
            'color': color,
            'material': material,
            'price': price,
            'offer': offer
        })
        
        flash(f'Đã thêm vét cưới "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='suit'))

@app.route('/partner/add_accessory', methods=['POST'])
def add_accessory():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        acc_type = request.form.get('acc_type') # 'male' or 'female'
        name = request.form.get('name')
        brand = request.form.get('brand')
        price = request.form.get('price')
        offer = request.form.get('offer')
        
        accessories.append({
            'type': acc_type,
            'image': filename,
            'name': name,
            'brand': brand,
            'price': price,
            'offer': offer
        })
        
        gender_str = "Nam" if acc_type == 'male' else "Nữ"
        flash(f'Đã thêm phụ kiện {gender_str} "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='accessory'))

@app.route('/partner/add_decoration', methods=['POST'])
def add_decoration():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        decor_type = request.form.get('decor_type') # 'stage_effect', 'stage_screen', 'table_chair'
        name = request.form.get('name')
        price = request.form.get('price')
        offer = request.form.get('offer')
        
        decorations.append({
            'type': decor_type,
            'image': filename,
            'name': name,
            'price': price,
            'offer': offer
        })
        
        flash(f'Đã thêm mục trang trí "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='decor'))

@app.route('/partner/add_media_service', methods=['POST'])
def add_media_service():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        media_type = request.form.get('media_type') # 'photo' or 'video'
        name = request.form.get('name')
        experience = request.form.get('experience')
        equipment = request.form.get('equipment')
        price = request.form.get('price')
        
        media_services.append({
            'type': media_type,
            'image': filename,
            'name': name,
            'experience': experience,
            'equipment': equipment,
            'price': price
        })
        
        service_str = "Chụp ảnh" if media_type == 'photo' else "Quay phim"
        flash(f'Đã thêm dịch vụ {service_str} "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='media'))

@app.route('/partner/add_ritual', methods=['POST'])
def add_ritual():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        ritual_type = request.form.get('ritual_type') # 'wine' or 'cake'
        name = request.form.get('name')
        tiers = request.form.get('tiers')
        height = request.form.get('height')
        width = request.form.get('width')
        
        rituals.append({
            'type': ritual_type,
            'image': filename,
            'name': name,
            'tiers': tiers,
            'height': height,
            'width': width
        })
        
        ritual_str = "Tháp rượu" if ritual_type == 'wine' else "Bánh cưới"
        flash(f'Đã thêm {ritual_str} "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='ritual'))

@app.route('/partner/add_personnel', methods=['POST'])
def add_personnel():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        p_type = request.form.get('p_type') # 'mc', 'band', 'singer'
        name = request.form.get('name')
        experience = request.form.get('experience')
        voice = request.form.get('voice')
        specialty = request.form.get('specialty')
        price = request.form.get('price')
        
        personnel.append({
            'type': p_type,
            'image': filename,
            'name': name,
            'experience': experience,
            'voice': voice,
            'specialty': specialty,
            'price': price
        })
        
        type_str = "MC"
        if p_type == 'band': type_str = "Ban nhạc"
        elif p_type == 'singer': type_str = "Ca sĩ"
        
        flash(f'Đã thêm {type_str} "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='personnel'))

@app.route('/partner/update_handbook', methods=['POST'])
def update_handbook():
    global handbook_content
    handbook_content = request.form.get('content', '')
    flash('Đã cập nhật nội dung Cẩm nang cưới thành công!', 'success')
    return redirect(url_for('partner', active='handbook'))

@app.route('/partner/add_invitation', methods=['POST'])
def add_invitation():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        name = request.form.get('name')
        paper_type = request.form.get('paper_type')
        price = request.form.get('price')
        
        invitations.append({
            'image': filename,
            'name': name,
            'paper_type': paper_type,
            'price': price
        })
        
        flash(f'Đã thêm thiệp cưới "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='invitation'))

@app.route('/partner/add_food', methods=['POST'])
def add_food():
    if 'image' not in request.files:
        flash('Không tìm thấy tệp hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    file = request.files['image']
    if file.filename == '':
        flash('Chưa chọn hình ảnh.', 'error')
        return redirect(url_for('partner'))
        
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        f_type = request.form.get('f_type') # 'alacarte', 'combo'
        name = request.form.get('name')
        ingredients = request.form.get('ingredients')
        price = request.form.get('price')
        
        foods.append({
            'type': f_type,
            'image': filename,
            'name': name,
            'ingredients': ingredients,
            'price': price
        })
        
        type_str = "Tự chọn" if f_type == 'alacarte' else "Gói combo"
        flash(f'Đã thêm thực đơn {type_str} "{name}" thành công!', 'success')
        
    return redirect(url_for('partner', active='food'))

@app.route('/partner/delete_restaurant/<int:index>', methods=['POST'])
def delete_restaurant(index):
    if 0 <= index < len(restaurants):
        deleted_name = restaurants[index]['name']
        restaurants.pop(index)
        flash(f'Đã xóa nhà hàng "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='restaurant'))

@app.route('/partner/delete_dress/<int:index>', methods=['POST'])
def delete_dress(index):
    if 0 <= index < len(dresses):
        deleted_name = dresses[index]['name']
        dresses.pop(index)
        flash(f'Đã xóa váy cưới "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='dress'))

@app.route('/partner/delete_suit/<int:index>', methods=['POST'])
def delete_suit(index):
    if 0 <= index < len(suits):
        deleted_name = suits[index]['name']
        suits.pop(index)
        flash(f'Đã xóa vét cưới "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='suit'))

@app.route('/partner/delete_accessory/<int:index>', methods=['POST'])
def delete_accessory(index):
    if 0 <= index < len(accessories):
        deleted_name = accessories[index]['name']
        accessories.pop(index)
        flash(f'Đã xóa phụ kiện "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='accessory'))

@app.route('/partner/delete_decoration/<int:index>', methods=['POST'])
def delete_decoration(index):
    if 0 <= index < len(decorations):
        deleted_name = decorations[index]['name']
        decorations.pop(index)
        flash(f'Đã xóa mục trang trí "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='decor'))

@app.route('/partner/delete_media_service/<int:index>', methods=['POST'])
def delete_media_service(index):
    if 0 <= index < len(media_services):
        deleted_name = media_services[index]['name']
        media_services.pop(index)
        flash(f'Đã xóa dịch vụ "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='media'))

@app.route('/partner/delete_ritual/<int:index>', methods=['POST'])
def delete_ritual(index):
    if 0 <= index < len(rituals):
        deleted_name = rituals[index]['name']
        rituals.pop(index)
        flash(f'Đã xóa mục "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='ritual'))

@app.route('/partner/delete_personnel/<int:index>', methods=['POST'])
def delete_personnel(index):
    if 0 <= index < len(personnel):
        deleted_name = personnel[index]['name']
        personnel.pop(index)
        flash(f'Đã xóa nhân sự "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='personnel'))

@app.route('/partner/delete_invitation/<int:index>', methods=['POST'])
def delete_invitation(index):
    if 0 <= index < len(invitations):
        deleted_name = invitations[index]['name']
        invitations.pop(index)
        flash(f'Đã xóa thiệp cưới "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='invitation'))

@app.route('/partner/delete_food/<int:index>', methods=['POST'])
def delete_food(index):
    if 0 <= index < len(foods):
        deleted_name = foods[index]['name']
        foods.pop(index)
        flash(f'Đã xóa món "{deleted_name}".', 'success')
    return redirect(url_for('partner', active='food'))


@app.route('/employee')
def employee_dashboard():
    if session.get('role') != 'Employee':
        flash('Bạn không có quyền truy cập trang này.', 'error')
        return redirect(url_for('index'))
        
    # Group messages by session_id
    conversations = {}
    for msg in customer_messages:
        sid = msg.get('session_id')
        if not sid:
            continue
        if sid not in conversations:
            conversations[sid] = {
                'session_id': sid,
                'customer_name': msg['customer_name'],
                'last_message': msg['content'],
                'time': msg['time'],
                'status': msg['status']
            }
        else:
            conversations[sid]['last_message'] = msg['content']
            conversations[sid]['time'] = msg['time']
            conversations[sid]['status'] = msg['status']
            
    conv_list = list(conversations.values())
    conv_list.sort(key=lambda x: x['time'], reverse=True) # basic sort
    
    conn = get_db_connection()
    user_info = conn.execute('''
        SELECT u.username, e.* 
        FROM users u JOIN employees e ON u.id = e.user_id 
        WHERE e.fullname = ? AND u.role = ?
    ''', (session.get('user_name'), 'Employee')).fetchone()
    conn.close()
    
    emp_details = dict(user_info) if user_info else {}

    return render_template('employee.html', conversations=conv_list, incidents=order_incidents, emp_details=emp_details)

@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'Admin':
        flash('Bạn không có quyền truy cập trang này.', 'error')
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    users_rows = conn.execute('''
        SELECT u.username, u.role, u.status,
               COALESCE(e.fullname, c.fullname, p.company_name, '') as fullname
        FROM users u
        LEFT JOIN employees e ON u.id = e.user_id
        LEFT JOIN customers c ON u.id = c.user_id
        LEFT JOIN partners p ON u.id = p.user_id
    ''').fetchall()
    conn.close()
    
    users_dict = {}
    for row in users_rows:
        users_dict[row['username']] = dict(row)
        
    return render_template('admin.html', users=users_dict)

@app.route('/admin/users/<username>/role', methods=['POST'])
def update_user_role(username):
    if session.get('role') != 'Admin':
        return redirect(url_for('index'))
    new_role = request.form.get('role')
    if new_role in ['Manager', 'Employee', 'Partner', 'Customer', 'Admin']:
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if user:
            conn.execute('UPDATE users SET role = ? WHERE username = ?', (new_role, username))
            conn.commit()
            flash(f'Đã cập nhật quyền của {username} thành {new_role}', 'success')
        conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/users/<username>/status', methods=['POST'])
def update_user_status(username):
    if session.get('role') != 'Admin':
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    if user:
        current_status = user['status']
        new_status = 'locked' if current_status == 'active' else 'active'
        conn.execute('UPDATE users SET status = ? WHERE username = ?', (new_status, username))
        conn.commit()
        flash(f'Đã đổi trạng thái của {username} thành {new_status}', 'success')
    conn.close()
    return redirect(url_for('admin_dashboard'))


from datetime import datetime

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    content_text = data.get('content', '')
    if content_text:
        customer_name = session.get('user_name', 'Khách vãng lai')
        if 'chat_session_id' not in session:
            session['chat_session_id'] = str(uuid.uuid4())
            session.modified = True
        
        chat_session_id = session['chat_session_id']
        new_id = len(customer_messages) + 1
        now_str = datetime.now().strftime('%H:%M %d/%m/%Y')
        
        customer_messages.append({
            'id': new_id,
            'session_id': chat_session_id,
            'customer_name': customer_name,
            'content': content_text,
            'time': now_str,
            'status': 'pending',
            'sender': 'customer'
        })
        return {'status': 'success'}
    return {'status': 'error'}

@app.route('/api/chat/messages', methods=['GET'])
def api_chat_messages():
    chat_session_id = session.get('chat_session_id')
    if not chat_session_id:
        return {'messages': []}
    
    user_msgs = [m for m in customer_messages if m.get('session_id') == chat_session_id]
    return {'messages': user_msgs}

@app.route('/api/chat/session/<session_id>', methods=['GET'])
def api_chat_session(session_id):
    if session.get('role') != 'Employee':
        return {'status': 'error', 'message': 'Unauthorized'}
    user_msgs = [m for m in customer_messages if m.get('session_id') == session_id]
    return {'messages': user_msgs}

@app.route('/api/chat/reply', methods=['POST'])
def api_chat_reply():
    if session.get('role') != 'Employee':
        return {'status': 'error', 'message': 'Unauthorized'}
        
    data = request.json
    session_id = data.get('session_id')
    reply_text = data.get('reply_text')
    
    if not session_id or not reply_text:
        return {'status': 'error'}
        
    # Find customer name from existing messages
    customer_name = 'Khách hàng'
    for m in customer_messages:
        if m.get('session_id') == session_id:
            customer_name = m.get('customer_name')
            m['status'] = 'resolved' # mark older messages resolved too
            
    new_id = len(customer_messages) + 1
    now_str = datetime.now().strftime('%H:%M %d/%m/%Y')
    
    customer_messages.append({
        'id': new_id,
        'session_id': session_id,
        'customer_name': customer_name,
        'content': reply_text,
        'time': now_str,
        'status': 'resolved',
        'sender': 'employee'
    })
    
    return {'status': 'success'}


# Mock data for Manager
paid_invoices = [
    {'id': 'HD-1001', 'customer': 'Trần Văn A', 'total': '50,000,000đ', 'date': '15/06/2026', 'status': 'Đã thanh toán'},
    {'id': 'HD-1002', 'customer': 'Lê Thị B', 'total': '120,000,000đ', 'date': '18/06/2026', 'status': 'Đã thanh toán'},
    {'id': 'HD-1003', 'customer': 'Nguyễn Văn C', 'total': '85,000,000đ', 'date': '19/06/2026', 'status': 'Đã thanh toán'}
]

@app.route('/manager')
def manager_dashboard():
    if session.get('role') != 'Manager':
        flash('Bạn không có quyền truy cập trang này.', 'error')
        return redirect(url_for('index'))
        
    conn = get_db_connection()
    employees = conn.execute("SELECT u.username, u.status, e.* FROM users u JOIN employees e ON u.id = e.user_id WHERE u.role = 'Employee'").fetchall()
    db_invoices = conn.execute("SELECT * FROM invoices ORDER BY id DESC").fetchall()
    db_bookings = conn.execute("SELECT * FROM bookings ORDER BY id DESC").fetchall()
    conn.close()
    
    emp_list = [dict(e) for e in employees]
    inv_list = [dict(i) for i in db_invoices]
    booking_list = [dict(b) for b in db_bookings]
    
    total_revenue = sum(inv['total_amount'] for inv in inv_list)
    total_contracts = len(inv_list)
    
    # Calculate daily revenue for chart
    daily_revenue = {}
    for inv in inv_list:
        date_str = inv['date'].split(' ')[0]
        daily_revenue[date_str] = daily_revenue.get(date_str, 0) + inv['total_amount']
        
    sorted_dates = sorted(daily_revenue.keys(), key=lambda d: datetime.strptime(d, "%d/%m/%Y"))
    chart_labels = json.dumps(sorted_dates)
    chart_data = json.dumps([daily_revenue[d] for d in sorted_dates])
    
    return render_template('manager.html', employees=emp_list, invoices=inv_list, bookings=booking_list, 
                           total_revenue=total_revenue, total_contracts=total_contracts,
                           chart_labels=chart_labels, chart_data=chart_data)

@app.route('/api/manager/booking/update', methods=['POST'])
def update_booking():
    if session.get('role') != 'Manager':
        return {'status': 'error', 'message': 'Unauthorized'}
        
    booking_id = request.form.get('id')
    status = request.form.get('status')
    
    if not booking_id or not status:
        return {'status': 'error', 'message': 'Thiếu thông tin'}
        
    conn = get_db_connection()
    try:
        conn.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))
        conn.commit()
        success = True
    except Exception as e:
        success = False
        print(e)
    finally:
        conn.close()
        
    if success:
        return {'status': 'success'}
    return {'status': 'error'}

@app.route('/api/manager/employee/update', methods=['POST'])
def update_employee():
    if session.get('role') != 'Manager':
        return {'status': 'error', 'message': 'Unauthorized'}
        
    username = request.form.get('username')
    start_date = request.form.get('start_date')
    phone = request.form.get('phone')
    address = request.form.get('address')
    dob = request.form.get('dob')
    position = request.form.get('position')
    email = request.form.get('email')
    rating = request.form.get('rating')
    
    # Provide old avatar link or empty
    avatar_url = request.form.get('avatar') 

    # Handle file upload if present
    file = request.files.get('avatar_file')
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        avatar_url = f'/static/uploads/{filename}'
    
    conn = get_db_connection()
    try:
        conn.execute("UPDATE users SET start_date = ?, phone = ?, address = ?, dob = ?, avatar = ?, position = ?, email = ?, rating = ? WHERE username = ? AND role = 'Employee'", 
                     (start_date, phone, address, dob, avatar_url, position, email, rating, username))
        conn.commit()
        success = True
    except Exception as e:
        success = False
        print(e)
    finally:
        conn.close()
        
    if success:
        return {'status': 'success'}
    return {'status': 'error'}

if __name__ == '__main__':
    app.run(debug=True, port=5000)
