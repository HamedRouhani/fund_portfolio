# excel_manager.py - اضافه کردن متدهای مورد نیاز
import os
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from config import Config


class ExcelManager:
    """مدیریت فایل‌های اکسل در پوشه data"""
    
    def __init__(self):
        self.data_folder = Path(Config.DATA_FOLDER)
        self._ensure_folder()
        self.columns = Config.COLUMNS
    
    def _ensure_folder(self):
        """اطمینان از وجود پوشه data"""
        try:
            self.data_folder.mkdir(exist_ok=True)
            print(f"[OK] پوشه داده: {self.data_folder.absolute()}")
        except Exception as e:
            print(f"[ERROR] خطا در ایجاد پوشه data: {e}")
    
    def get_file_path(self, fund_name):
        """دریافت مسیر کامل فایل اکسل یک صندوق"""
        return self.data_folder / f"{fund_name}.xlsx"
    
    def read_fund_data(self, fund_name):
        """
        خواندن داده‌های یک صندوق از فایل اکسل
        برگرداند: لیست دیکشنری‌ها
        """
        file_path = self.get_file_path(fund_name)
        
        if not file_path.exists():
            return []
        
        try:
            wb = load_workbook(file_path)
            ws = wb.active
            
            # خواندن هدرها (سطر اول)
            headers = []
            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row=1, column=col).value
                if cell_value:
                    headers.append(str(cell_value))
            
            # اگر هدرها با ستون‌های مورد نظر مطابقت ندارد، از ستون‌های پیش‌فرض استفاده کن
            if not headers or len(headers) < len(self.columns):
                headers = self.columns
            
            # خواندن داده‌ها
            data = []
            for row in range(2, ws.max_row + 1):
                record = {}
                has_data = False
                for col_idx, header in enumerate(headers, start=1):
                    if col_idx <= ws.max_column:
                        value = ws.cell(row=row, column=col_idx).value
                        if value is not None:
                            has_data = True
                        record[header] = value
                
                # فقط رکوردهایی که تاریخ دارند و داده دارند
                if record.get('تاریخ') and has_data:
                    data.append(record)
            
            # مرتب‌سازی بر اساس تاریخ (جدیدترین اول)
            data.sort(key=lambda x: str(x.get('تاریخ', '')), reverse=True)
            
            return data
            
        except Exception as e:
            print(f"[ERROR] خطا در خواندن فایل {fund_name}: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def write_fund_data(self, fund_name, records):
        """
        نوشتن داده‌ها در فایل اکسل
        records: لیست دیکشنری‌ها
        """
        if not records:
            return False
        
        file_path = self.get_file_path(fund_name)
        
        try:
            wb = Workbook()
            ws = wb.active
            
            # نوشتن هدرها
            headers = self.columns
            for col_idx, header in enumerate(headers, start=1):
                ws.cell(row=1, column=col_idx, value=header)
            
            # نوشتن داده‌ها
            for row_idx, record in enumerate(records, start=2):
                for col_idx, header in enumerate(headers, start=1):
                    value = record.get(header)
                    ws.cell(row=row_idx, column=col_idx, value=value)
            
            # تنظیم عرض ستون‌ها
            for col_idx in range(1, len(headers) + 1):
                ws.column_dimensions[get_column_letter(col_idx)].width = 15
            
            wb.save(file_path)
            print(f"[SAVE] {fund_name}: {len(records)} رکورد ذخیره شد")
            return True
            
        except Exception as e:
            print(f"[ERROR] خطا در ذخیره فایل {fund_name}: {e}")
            return False
    
    def append_fund_data(self, fund_name, new_records):
        """
        افزودن رکوردهای جدید به فایل اکسل (برای سازگاری با کد قبلی)
        در روش جدید، کل فایل جایگزین می‌شود
        """
        if not new_records:
            return 0
        
        # در روش جدید، کل داده‌ها را می‌نویسیم
        return self.write_fund_data(fund_name, new_records)
    
    def get_latest_date(self, fund_name):
        """دریافت آخرین تاریخ موجود"""
        data = self.read_fund_data(fund_name)
        if data:
            return data[0].get('تاریخ')
        return None
    
    def get_fund_summary(self, fund_name):
        """دریافت خلاصه اطلاعات یک صندوق"""
        data = self.read_fund_data(fund_name)
        
        if not data:
            return {
                'name': fund_name,
                'total_records': 0,
                'latest_date': None,
                'latest_data': None
            }
        
        return {
            'name': fund_name,
            'total_records': len(data),
            'latest_date': data[0].get('تاریخ') if data else None,
            'latest_data': data[0] if data else None
        }
    
    def delete_fund_file(self, fund_name):
        """حذف فایل اکسل"""
        file_path = self.get_file_path(fund_name)
        if file_path.exists():
            file_path.unlink()
            return True
        return False
    
    def export_all_to_excel(self):
        """خروجی گرفتن از تمام صندوق‌ها در یک فایل"""
        output_path = self.data_folder / "all_funds_combined.xlsx"
        
        wb = Workbook()
        # حذف شیت پیش‌فرض
        wb.remove(wb.active)
        
        for fund_name in Config.FUNDS.keys():
            data = self.read_fund_data(fund_name)
            if data:
                ws = wb.create_sheet(title=fund_name[:31])  # محدودیت نام شیت
                
                # هدرها
                headers = self.columns
                for col_idx, header in enumerate(headers, start=1):
                    ws.cell(row=1, column=col_idx, value=header)
                
                # داده‌ها
                for row_idx, record in enumerate(data, start=2):
                    for col_idx, header in enumerate(headers, start=1):
                        ws.cell(row=row_idx, column=col_idx, value=record.get(header))
        
        wb.save(output_path)
        return output_path
    
    def create_sample_file(self, fund_name):
        """ایجاد فایل نمونه برای یک صندوق"""
        records = [{
            'تاریخ': '1403/01/01',
            'ا.سهام': 0,
            '% سهام': 0,
            'ا.اوراق': 0,
            '% اوراق': 0,
            'ا.صندوق': 0,
            '% صندوق': 0,
            'ا.گواهی کالا': 0,
            '% گواهی': 0,
            'ا.سپرده': 0,
            '% سپرده': 0,
            'ا.نقد': 0,
            '% نقد': 0,
            'ا.سایر': 0,
            '% سایر': 0
        }]
        return self.write_fund_data(fund_name, records)