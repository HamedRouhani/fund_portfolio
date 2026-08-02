# passenger_wsgi.py
import sys
import os

# اضافه کردن مسیر پروژه به sys.path
project_path = os.path.dirname(os.path.abspath(__file__))
if project_path not in sys.path:
    sys.path.insert(0, project_path)

# تنظیم متغیرهای محیطی قبل از ایمپورت
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
os.environ['NUMEXPR_NUM_THREADS'] = '1'

try:
    # ایمپورت اپلیکیشن
    from main import app as application
    print("[OK] Application loaded successfully")
except Exception as e:
    print(f"[ERROR] Failed to load application: {e}")
    # ایجاد یک اپلیکیشن ساده برای نمایش خطا
    from flask import Flask
    application = Flask(__name__)
    
    @application.route('/')
    def error_page():
        return f"""
        <h1>Application Error</h1>
        <p>Error: {str(e)}</p>
        <p>Please check the logs for more details.</p>
        """