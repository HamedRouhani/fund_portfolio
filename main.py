# main.py - فایل اصلی (بدون بروزرسانی)

from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
import logging
import os
import sys
from pathlib import Path

# تنظیم encoding برای محیط هاست
if sys.stdout.encoding != 'UTF-8':
    sys.stdout.reconfigure(encoding='utf-8')

# تنظیم لاگ
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# اضافه کردن مسیر پروژه به sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from excel_manager import ExcelManager
from utils import get_persian_name

# ایجاد اپلیکیشن
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY

# ایجاد پوشه data در صورت عدم وجود
Path(Config.DATA_FOLDER).mkdir(exist_ok=True)
print("Data folder: {}".format(Path(Config.DATA_FOLDER).absolute()))

# نمونه کلاس مدیریت اکسل
excel_manager = ExcelManager()


@app.route('/')
def index():
    """
    صفحه اصلی - نمایش لیست صندوق‌ها با لینک دانلود مستقیم
    """
    funds = []
    for fund_name in Config.FUNDS.keys():
        summary = excel_manager.get_fund_summary(fund_name)
        fund_info = Config.FUNDS.get(fund_name, {})
        funds.append({
            'name': fund_name,
            'name_persian': get_persian_name(fund_name),
            'total_records': summary['total_records'],
            'latest_date': summary['latest_date'],
            'download_url': fund_info.get('url', '#'),
            'file_exists': summary['total_records'] > 0
        })
    
    return render_template('index.html', funds=funds)


@app.route('/fund/<fund_name>')
def fund_detail(fund_name):
    """
    نمایش جزئیات یک صندوق
    """
    if fund_name not in Config.FUNDS:
        flash('Fund not found', 'error')
        return redirect(url_for('index'))
    
    records = excel_manager.read_fund_data(fund_name)
    summary = excel_manager.get_fund_summary(fund_name)
    fund_info = Config.FUNDS.get(fund_name, {})
    
    return render_template(
        'detail.html',
        fund_name=fund_name,
        fund_persian=get_persian_name(fund_name),
        records=records,
        total_records=summary['total_records'],
        latest_date=summary['latest_date'],
        columns=Config.COLUMNS,
        download_url=fund_info.get('url', '#')
    )


@app.route('/upload/<fund_name>', methods=['POST'])
def upload_file(fund_name):
    """
    آپلود فایل اکسل برای یک صندوق (جایگزینی فایل قبلی)
    """
    if fund_name not in Config.FUNDS:
        flash('Fund not found', 'error')
        return jsonify({'status': 'error', 'message': 'Fund not found'}), 404
    
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return jsonify({'status': 'error', 'message': 'No file selected'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected', 'error')
        return jsonify({'status': 'error', 'message': 'No file selected'}), 400
    
    # بررسی پسوند فایل
    if not file.filename.endswith(('.xlsx', '.xls')):
        flash('File must be Excel format (xlsx or xls)', 'error')
        return jsonify({'status': 'error', 'message': 'Invalid file format'}), 400
    
    try:
        # ذخیره فایل
        file_path = excel_manager.get_file_path(fund_name)
        file.save(file_path)
        
        # بررسی اینکه فایل قابل خواندن است
        data = excel_manager.read_fund_data(fund_name)
        
        if not data:
            # اگر فایل خوانده نشد، فایل را پاک کن
            file_path.unlink()
            flash('Uploaded file cannot be read or format is incorrect', 'error')
            return jsonify({'status': 'error', 'message': 'File cannot be read'}), 400
        
        flash('File for {} uploaded successfully. {} records read.'.format(get_persian_name(fund_name), len(data)), 'success')
        
        return jsonify({
            'status': 'success',
            'message': 'File uploaded successfully',
            'total_records': len(data),
            'latest_date': data[0].get('تاریخ') if data else None
        })
        
    except Exception as e:
        logger.error("Error uploading file for {}: {}".format(fund_name, e))
        flash('Error uploading file: {}'.format(str(e)), 'error')
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/export/<fund_name>')
def export_data(fund_name):
    """
    خروجی اکسل از داده‌های یک صندوق (دانلود از سرور خودمون)
    """
    if fund_name not in Config.FUNDS:
        flash('Fund not found', 'error')
        return redirect(url_for('index'))
    
    file_path = excel_manager.get_file_path(fund_name)
    
    if file_path.exists():
        return send_file(
            file_path,
            download_name='{}.xlsx'.format(fund_name),
            as_attachment=True,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    else:
        flash('No data to export', 'warning')
        return redirect(url_for('fund_detail', fund_name=fund_name))


@app.route('/export-all')
def export_all_data():
    """
    خروجی اکسل از تمام داده‌ها (هر صندوق یک شیت)
    """
    output_path = excel_manager.export_all_to_excel()
    
    if output_path.exists():
        return send_file(
            output_path,
            download_name='all_funds_data.xlsx',
            as_attachment=True,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    else:
        flash('No data to export', 'warning')
        return redirect(url_for('index'))


@app.route('/api/fund/<fund_name>/data')
def api_fund_data(fund_name):
    """
    API برای دریافت داده‌های یک صندوق (فرمت JSON)
    """
    if fund_name not in Config.FUNDS:
        return jsonify({'error': 'Fund not found'}), 404
    
    limit = request.args.get('limit', 50, type=int)
    data = excel_manager.read_fund_data(fund_name)
    
    return jsonify({
        'fund_name': fund_name,
        'total': len(data),
        'data': data[:limit]
    })


@app.route('/api/funds')
def api_funds_list():
    """
    API برای دریافت لیست صندوق‌ها
    """
    funds = []
    for fund_name in Config.FUNDS.keys():
        summary = excel_manager.get_fund_summary(fund_name)
        funds.append({
            'name': fund_name,
            'name_persian': get_persian_name(fund_name),
            'total_records': summary['total_records'],
            'latest_date': summary['latest_date']
        })
    
    return jsonify(funds)


@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html', error='Page not found'), 404


@app.errorhandler(500)
def internal_error(e):
    return render_template('base.html', error='Internal server error'), 500


if __name__ == '__main__':
    print("Starting Flask application...")
    print("Project path: {}".format(os.path.dirname(os.path.abspath(__file__))))
    app.run(debug=True, host='0.0.0.0', port=5003)