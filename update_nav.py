import glob, os

for filepath in glob.glob(r'd:\TiecCuoi\frontend\templates\*.html'):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'categories-list' in content and 'url_for(\'booking\')' not in content:
        target = '</ul>'
        new_item = '        <li onclick="window.location.href=\'{{ url_for(\'booking\') }}\'"><i class="fa-solid fa-calendar-check"></i>Đặt lịch<br>cưới</li>\n      '
        content = content.replace(target, new_item + target)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'Updated {os.path.basename(filepath)}')
