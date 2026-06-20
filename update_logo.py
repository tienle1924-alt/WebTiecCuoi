import os
import re

frontend_dir = 'd:/TiecCuoi/frontend/templates'

new_logo = r'''      <div class="logo">
        <a href="{{ url_for('index') }}" style="display: flex; flex-direction: column; align-items: center; gap: 5px; line-height: 1; text-decoration: none; color: inherit;">
          <span style="font-family: serif; font-size: 36px; font-weight: 700; letter-spacing: 2px; color: var(--primary-gold);">CHP</span>
          <span style="font-size: 11px; font-weight: 500; letter-spacing: 1.5px; color: #ccc; text-transform: uppercase; font-family: 'Inter', sans-serif;">KHỞI NGUYÊN CỦA SỰ TRỌN VẸN</span>
        </a>
      </div>'''

# We also need to fix index.html because it currently lacks the <a> tag around the logo
# Regex to match the logo div entirely.
logo_pattern = re.compile(r'      <div class="logo".*?>.*?</div>', re.DOTALL)

for filename in os.listdir(frontend_dir):
    if filename.endswith('.html'):
        path = os.path.join(frontend_dir, filename)
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Only replace the top header logo, which is usually the first one or we can just replace all of them.
        # Wait, the footer also has a logo: <div class="logo footer-logo">
        # So we should only match <div class="logo"> or <div class="logo" style="..."> that doesn't have footer-logo.
        
        # A more specific pattern for the top logo:
        # It usually comes after <div class="container">\n      <div class="logo">
        
        def replacer(match):
            return r'    <div class="container">\n' + new_logo
            
        new_content = re.sub(r'    <div class="container">\s*<div class="logo".*?>.*?</div>\s*</a>\s*</div>|    <div class="container">\s*<div class="logo".*?>.*?</div>', replacer, content, flags=re.DOTALL)
        
        # Simpler approach: find the logo block in header
        header_pattern = re.compile(r'(<header class="main-header">\s*<div class="container">\s*)<div class="logo".*?>.*?</div>(\s*<div class="user-actions"|\s*<div class="search-bar"|\s*<a href=")', re.DOTALL)
        
        new_content2 = header_pattern.sub(r'\1' + new_logo + r'\2', content)
        
        if new_content2 != content:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content2)
            print(f"Updated logo in {filename}")
        else:
            # Maybe the pattern didn't match. Let's do a fallback
            pass

