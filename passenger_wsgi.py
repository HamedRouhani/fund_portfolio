# passenger_wsgi.py
import sys
import os

# تنظیم مسیر پروژه
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_DIR)

# تنظیم مسیر محیط مجازی
VENV_SITE = '/home/mostafa2/virtualenv/main/3.12/lib/python3.12/site-packages'
if os.path.exists(VENV_SITE):
    sys.path.insert(0, VENV_SITE)

# تنظیم encoding برای محیط هاست
import sys
if sys.stdout.encoding != 'UTF-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# از main.py import کن
try:
    from main import app as application
    print("Application loaded successfully")
except Exception as e:
    print("Error loading application: {}".format(e))
    raise