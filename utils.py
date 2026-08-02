# utils.py
import os
import shutil
from datetime import datetime
from werkzeug.utils import secure_filename
from config import ALLOWED_EXTENSIONS, DATA_DIR

def create_data_directory():
    """ایجاد پوشه data اگر وجود نداشته باشد"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"[OK] Data directory created: {DATA_DIR}")
    return DATA_DIR

def allowed_file(filename):
    """بررسی مجاز بودن پسوند فایل"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_manual_excel(fund_key, uploaded_file):
    """ذخیره فایل آپلود شده"""
    if not uploaded_file:
        return False, "No file selected", None
    
    if not allowed_file(uploaded_file.filename):
        return False, f"File format not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}", None
    
    try:
        create_data_directory()
        
        original_filename = secure_filename(uploaded_file.filename)
        extension = original_filename.rsplit('.', 1)[1].lower()
        new_filename = f"{fund_key}.{extension}"
        file_path = os.path.join(DATA_DIR, new_filename)
        
        uploaded_file.save(file_path)
        log_upload(fund_key, file_path)
        
        return True, f"File saved: {file_path}", file_path
        
    except Exception as e:
        return False, f"Error: {str(e)}", None

def log_upload(fund_key, file_path):
    """ثبت تاریخچه آپلود"""
    log_file = os.path.join(DATA_DIR, 'upload_log.txt')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] {fund_key} -> {os.path.basename(file_path)}\n"
    
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)
    except Exception as e:
        print(f"[WARNING] Error writing log: {e}")

def get_fund_excel_path(fund_key):
    """دریافت مسیر فایل اکسل یک صندوق"""
    create_data_directory()
    
    # بررسی تمام پسوندهای مجاز
    for ext in ALLOWED_EXTENSIONS:
        file_path = os.path.join(DATA_DIR, f"{fund_key}.{ext}")
        print(f"[DEBUG] Checking: {file_path} - exists: {os.path.exists(file_path)}")
        if os.path.exists(file_path):
            return file_path
    
    # اگر فایل با نام دقیق پیدا نشد، جستجوی موردی
    for filename in os.listdir(DATA_DIR):
        if filename.endswith(tuple(ALLOWED_EXTENSIONS)):
            base_name = filename.rsplit('.', 1)[0]
            if base_name.lower() == fund_key.lower():
                file_path = os.path.join(DATA_DIR, filename)
                print(f"[DEBUG] Found by case-insensitive: {file_path}")
                return file_path
    
    print(f"[DEBUG] No file found for fund: {fund_key}")
    return None

def get_all_fund_files():
    """لیست تمام فایل‌های آپلود شده"""
    create_data_directory()
    files = []
    
    for filename in os.listdir(DATA_DIR):
        if filename.endswith(tuple(ALLOWED_EXTENSIONS)):
            fund_key = filename.rsplit('.', 1)[0]
            file_path = os.path.join(DATA_DIR, filename)
            files.append({
                'fund_key': fund_key,
                'filename': filename,
                'path': file_path,
                'size': os.path.getsize(file_path),
                'modified': datetime.fromtimestamp(os.path.getmtime(file_path))
            })
    
    return files

def get_file_info(fund_key):
    """دریافت اطلاعات کامل فایل یک صندوق"""
    file_path = get_fund_excel_path(fund_key)
    if file_path and os.path.exists(file_path):
        return {
            'path': file_path,
            'filename': os.path.basename(file_path),
            'size': os.path.getsize(file_path),
            'modified': datetime.fromtimestamp(os.path.getmtime(file_path))
        }
    return None