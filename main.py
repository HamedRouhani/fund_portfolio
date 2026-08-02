# main.py - قسمت ابتدای فایل
import os
import sys
import warnings
import traceback

# ====== تنظیمات اولیه برای جلوگیری از خطاهای OpenBLAS ======
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
os.environ['NUMEXPR_NUM_THREADS'] = '1'
os.environ['PYTHONHASHSEED'] = '0'

# غیرفعال کردن برخی هشدارها
warnings.filterwarnings('ignore', category=UserWarning, module='openpyxl')
# =========================================================

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from config import FUNDS, DATA_DIR, MAX_CONTENT_LENGTH
from utils import save_manual_excel, get_all_fund_files, create_data_directory, get_fund_excel_path
from excel_manager import ExcelManager
from chart_generator import ChartGenerator  # <-- این خط را اضافه کنید

# ایجاد اپلیکیشن Flask
app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# ایجاد پوشه data
create_data_directory()

# ایجاد نمونه از ExcelManager
try:
    excel_manager = ExcelManager()
    print("[OK] ExcelManager initialized successfully")
except Exception as e:
    print(f"[ERROR] Error initializing ExcelManager: {e}")
    traceback.print_exc()
    # ایجاد یک نمونه ساده در صورت خطا
    class DummyExcelManager:
        def get_fund_data(self, *args, **kwargs): return None
        def get_all_funds(self): return {}
        def get_fund_list(self): return []
        def reload_fund(self, *args): return False
        def clear_cache(self): pass
    excel_manager = DummyExcelManager()

# ==================== روت‌های اصلی ====================

@app.route('/')
def index():
    return render_template('funds_list.html', funds=FUNDS, utils=None)

@app.route('/funds')
def show_funds():
    return render_template('funds_list.html', funds=FUNDS, utils=None)

@app.route('/fund/<fund_key>')
def show_fund_detail(fund_key):
    """نمایش جزئیات یک صندوق خاص"""
    if fund_key not in FUNDS:
        return "Fund not found", 404
    
    fund_info = FUNDS[fund_key]
    
    # دریافت اطلاعات فایل با تابع جدید
    from utils import get_file_info, get_fund_excel_path
    
    file_info = get_file_info(fund_key)
    file_exists = file_info is not None
    file_path = file_info['path'] if file_info else None
    
    print(f"[DEBUG] Fund: {fund_key}, File exists: {file_exists}, Path: {file_path}")
    
    # دریافت داده‌های صندوق از اکسل
    fund_data = None
    error_message = None
    
    if file_exists:
        try:
            print(f"[INFO] Loading data for fund: {fund_key}")
            fund_data = excel_manager.get_fund_data(fund_key)
            print(f"[DEBUG] Fund data type: {type(fund_data)}")
            
            if fund_data is not None:
                if hasattr(fund_data, 'shape'):
                    print(f"[DEBUG] Data shape: {fund_data.shape}")
                    print(f"[DEBUG] Columns: {list(fund_data.columns)}")
                else:
                    print(f"[DEBUG] Data is not a DataFrame: {type(fund_data)}")
            else:
                error_message = "No data available for this fund"
                print(f"[WARNING] No data for {fund_key}")
                
        except Exception as e:
            error_message = f"Error loading data: {str(e)}"
            print(f"[ERROR] Error loading fund data: {e}")
            import traceback
            traceback.print_exc()
    else:
        error_message = "No Excel file uploaded for this fund"
        print(f"[WARNING] No file for {fund_key}")
    
    return render_template('fund_detail.html', 
                         fund=fund_info,
                         fund_key=fund_key,
                         fund_data=fund_data,
                         file_exists=file_exists,
                         file_path=file_path,
                         file_info=file_info,
                         error_message=error_message,
                         utils=None)

@app.route('/upload/<fund_key>', methods=['GET', 'POST'])
def upload_excel(fund_key):
    if fund_key not in FUNDS:
        return "Fund not found", 404
    
    fund_info = FUNDS[fund_key]
    
    if request.method == 'POST':
        if 'excel_file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['excel_file']
        
        if file.filename == '':
            flash('Please select a file', 'error')
            return redirect(request.url)
        
        success, message, file_path = save_manual_excel(fund_key, file)
        
        if success:
            flash(message, 'success')
            try:
                # بروزرسانی کش
                excel_manager.reload_fund(fund_key)
                print(f"[OK] Cache updated for {fund_key}")
            except Exception as e:
                print(f"[WARNING] Error reloading cache: {e}")
            return redirect(url_for('show_fund_detail', fund_key=fund_key))
        else:
            flash(message, 'error')
            return redirect(request.url)
    
    return render_template('upload_form.html', 
                         fund=fund_info, 
                         fund_key=fund_key)

@app.route('/download/<fund_key>')
def download_fund_excel(fund_key):
    if fund_key not in FUNDS:
        return "Fund not found", 404
    
    from utils import get_fund_excel_path
    from flask import send_file
    
    file_path = get_fund_excel_path(fund_key)
    
    if file_path and os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        flash('No Excel file found for this fund', 'error')
        return redirect(url_for('show_fund_detail', fund_key=fund_key))

@app.route('/files')
def list_files():
    files = get_all_fund_files()
    return render_template('file_list.html', files=files)

@app.route('/debug/fund/<fund_key>')
def debug_fund(fund_key):
    """صفحه دیباگ برای نمایش اطلاعات خام صندوق"""
    if fund_key not in FUNDS:
        return "Fund not found", 404
    
    file_path = get_fund_excel_path(fund_key)
    
    if not file_path or not os.path.exists(file_path):
        return f"No file found for {fund_key}"
    
    try:
        # خواندن مستقیم فایل
        import pandas as pd
        df_dict = pd.read_excel(file_path, sheet_name=None)
        
        result = {
            'fund_key': fund_key,
            'file_path': file_path,
            'sheets': {}
        }
        
        for sheet_name, df in df_dict.items():
            result['sheets'][sheet_name] = {
                'shape': df.shape,
                'columns': list(df.columns),
                'head': df.head(10).to_dict(orient='records')
            }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== روت‌های جدید برای نمودارها ====================

@app.route('/fund/<fund_key>/charts')
def show_fund_charts(fund_key):
    """نمایش نمودارهای صندوق"""
    if fund_key not in FUNDS:
        return "Fund not found", 404
    
    fund_info = FUNDS[fund_key]
    
    # دریافت داده‌های صندوق
    fund_data = excel_manager.get_fund_data(fund_key)
    
    charts_data = {}
    chart_generator = ChartGenerator()
    
    if fund_data is not None:
        # اگر داده‌ها به صورت دیکشنری از شیت‌ها هستند
        if isinstance(fund_data, dict):
            # از اولین شیت که داده دارد استفاده می‌کنیم
            for sheet_name, df in fund_data.items():
                if len(df) > 0:
                    charts_data = chart_generator.generate_all_charts(df, fund_key)
                    if charts_data:
                        break
        # اگر داده‌ها به صورت دیتافریم هستند
        elif hasattr(fund_data, 'shape'):
            charts_data = chart_generator.generate_all_charts(fund_data, fund_key)
    
    return render_template('fund_charts.html',
                         fund=fund_info,
                         fund_key=fund_key,
                         charts=charts_data,
                         periods=['daily', 'weekly', 'monthly', 'quarterly', 'semiannual', 'yearly'])

@app.route('/api/fund/<fund_key>/charts/<period>')
def api_fund_charts(fund_key, period):
    """API برای دریافت داده‌های نمودار"""
    if fund_key not in FUNDS:
        return jsonify({'error': 'Fund not found'}), 404
    
    if period not in ['daily', 'weekly', 'monthly', 'quarterly', 'semiannual', 'yearly']:
        return jsonify({'error': 'Invalid period'}), 400
    
    fund_data = excel_manager.get_fund_data(fund_key)
    
    if fund_data is None:
        return jsonify({'error': 'No data available'}), 404
    
    chart_generator = ChartGenerator()
    
    # استخراج داده‌ها
    if isinstance(fund_data, dict):
        df = None
        for sheet_name, df_sheet in fund_data.items():
            if len(df_sheet) > 0:
                df = df_sheet
                break
    else:
        df = fund_data
    
    if df is None or len(df) == 0:
        return jsonify({'error': 'No data in DataFrame'}), 404
    
    # تشخیص ستون‌ها
    date_col = chart_generator.detect_date_column(df)
    numeric_cols = chart_generator.detect_numeric_columns(df)
    
    if len(numeric_cols) == 0:
        return jsonify({'error': 'No numeric columns found'}), 404
    
    # میانگین‌گیری
    resampled, cols = chart_generator.resample_data(df, date_col, numeric_cols, period)
    
    if resampled is None or len(resampled) == 0:
        return jsonify({'error': f'No data for period {period}'}), 404
    
    # تبدیل به JSON
    result = {
        'period': period,
        'columns': cols,
        'data': resampled.reset_index().to_dict(orient='records')
    }
    
    return jsonify(result)

@app.route('/api/funds')
def api_funds():
    return jsonify(FUNDS)

@app.route('/api/fund/<fund_key>')
def api_fund_data(fund_key):
    if fund_key not in FUNDS:
        return jsonify({'error': 'Fund not found'}), 404
    
    try:
        data = excel_manager.get_fund_data(fund_key)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
    if data is None:
        return jsonify({'error': 'No data available for this fund'}), 404
    
    try:
        result = {}
        if isinstance(data, dict):
            for sheet_name, df in data.items():
                if hasattr(df, 'to_dict'):
                    result[sheet_name] = df.to_dict(orient='records')
                else:
                    result[sheet_name] = df
        else:
            if hasattr(data, 'to_dict'):
                result = data.to_dict(orient='records')
            else:
                result = data
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== اجرای برنامه ====================

if __name__ == '__main__':
    print("[INFO] Starting Fund Portfolio Application...")
    print(f"[INFO] Data directory: {DATA_DIR}")
    print(f"[INFO] Funds loaded: {len(FUNDS)}")
    app.run(debug=True, host='0.0.0.0', port=5003)