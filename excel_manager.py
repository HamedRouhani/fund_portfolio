# excel_manager.py
import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config import DATA_DIR, CACHE_DURATION_MINUTES
from utils import get_fund_excel_path

# تنظیم encoding برای خروجی
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

class ExcelManager:
    def __init__(self):
        self.cache = {}
        self.last_read_time = None
        self.cache_duration = timedelta(minutes=CACHE_DURATION_MINUTES)
        self.data_dir = DATA_DIR
        print("[INFO] Excel Manager initialized")

    def _read_excel_file(self, file_path):
        """خواندن فایل اکسل با ساختار: تاریخ | مبلغ | نسبت | مبلغ | نسبت | ..."""
        try:
            print("[DEBUG] Reading: " + file_path)
            
            # خواندن فایل بدون هدر
            df_raw = pd.read_excel(file_path, header=None)
            
            # پیدا کردن ردیف هدر (جایی که "تاریخ" در ستون اول است)
            header_idx = None
            for idx in range(len(df_raw)):
                if pd.notna(df_raw.iloc[idx, 0]):
                    val = str(df_raw.iloc[idx, 0]).strip()
                    if val == 'تاریخ':
                        header_idx = idx
                        break
            
            if header_idx is None:
                print("[ERROR] Header not found")
                return None
            
            print("[DEBUG] Header at row " + str(header_idx))
            
            # استخراج نام دارایی‌ها از ردیف قبل از هدر (ردیف 0)
            asset_names = []
            for col_idx in range(1, len(df_raw.columns), 2):
                if col_idx < len(df_raw.iloc[0]):
                    val = str(df_raw.iloc[0, col_idx]).strip()
                    if val and val not in ['مبلغ (میلیون ریال)', 'نسبت از کل دارایی', 'nan', '']:
                        # فقط نام دارایی را ذخیره کن
                        asset_names.append(val)
            
            # اگر نامی پیدا نشد، از نام‌های پیش‌فرض استفاده کن
            if len(asset_names) == 0:
                asset_names = ['سهام', 'اوراق_مشارکت', 'واحد_صندوق', 'گواهی_سپرده_کالایی', 
                               'سپرده_بانکی', 'وجه_نقد', 'سایر_دارایی‌ها', 'پنج_سهم']
            
            # حذف کاراکترهای خاص از نام‌ها برای جلوگیری از خطا
            clean_asset_names = []
            for name in asset_names:
                # حذف فاصله‌ها و کاراکترهای خاص
                clean_name = name.replace(' ', '_').replace('(', '').replace(')', '').replace('،', '')
                clean_asset_names.append(clean_name)
            
            asset_names = clean_asset_names
            
            print("[DEBUG] Found " + str(len(asset_names)) + " assets")
            
            # داده‌ها از ردیف بعد از هدر
            data_df = df_raw.iloc[header_idx + 1:].copy()
            data_df = data_df.dropna(how='all')
            
            if len(data_df) == 0:
                print("[ERROR] No data")
                return None
            
            print("[DEBUG] Found " + str(len(data_df)) + " data rows")
            
            # استخراج تاریخ‌ها (ستون 0)
            dates = []
            valid_indices = []
            for idx, val in enumerate(data_df.iloc[:, 0]):
                if pd.notna(val):
                    date_str = str(val).strip()
                    if date_str and date_str != '' and '/' in date_str:
                        dates.append(date_str)
                        valid_indices.append(idx)
            
            if len(dates) == 0:
                print("[ERROR] No valid dates")
                return None
            
            print("[DEBUG] Found " + str(len(dates)) + " valid dates")
            
            # ساخت دیتافریم
            result_df = pd.DataFrame()
            result_df['تاریخ'] = dates
            
            # استخراج داده‌های عددی برای هر دارایی
            for i, asset_name in enumerate(asset_names):
                amount_col = 1 + (i * 2)
                if amount_col < len(data_df.columns):
                    amount_values = []
                    for idx in valid_indices:
                        if idx < len(data_df):
                            val = data_df.iloc[idx, amount_col]
                            try:
                                if pd.notna(val):
                                    if isinstance(val, (int, float)):
                                        amount_values.append(float(val))
                                    else:
                                        clean_val = str(val).replace(',', '').strip()
                                        amount_values.append(float(clean_val) if clean_val else 0)
                                else:
                                    amount_values.append(0)
                            except:
                                amount_values.append(0)
                    
                    while len(amount_values) < len(dates):
                        amount_values.append(0)
                    
                    result_df[asset_name + '_مبلغ'] = amount_values[:len(dates)]
                    
                    percent_col = 2 + (i * 2)
                    if percent_col < len(data_df.columns):
                        percent_values = []
                        for idx in valid_indices:
                            if idx < len(data_df):
                                val = data_df.iloc[idx, percent_col]
                                try:
                                    if pd.notna(val):
                                        if isinstance(val, (int, float)):
                                            percent_values.append(float(val))
                                        else:
                                            clean_val = str(val).replace(',', '').strip()
                                            percent_values.append(float(clean_val) if clean_val else 0)
                                    else:
                                        percent_values.append(0)
                                except:
                                    percent_values.append(0)
                        
                        while len(percent_values) < len(dates):
                            percent_values.append(0)
                        
                        result_df[asset_name + '_درصد'] = percent_values[:len(dates)]
            
            # تنظیم تاریخ به عنوان ایندکس
            try:
                new_dates = []
                for d in result_df['تاریخ']:
                    try:
                        parts = str(d).split('/')
                        if len(parts) == 3:
                            new_dates.append(pd.Timestamp(f"{parts[0]}-{parts[1]}-{parts[2]}"))
                        else:
                            new_dates.append(pd.NaT)
                    except:
                        new_dates.append(pd.NaT)
                
                result_df['تاریخ'] = new_dates
                result_df = result_df[result_df['تاریخ'].notna()]
                result_df = result_df.set_index('تاریخ')
                result_df = result_df.sort_index()
            except Exception as e:
                print("[WARNING] Date conversion: " + str(e))
            
            print("[SUCCESS] " + str(len(result_df)) + " rows, " + str(len(result_df.columns)) + " columns")
            
            # ذخیره یک نمونه برای دیباگ
            debug_path = os.path.join(os.path.dirname(file_path), 'debug_output.csv')
            try:
                result_df.to_csv(debug_path, encoding='utf-8')
                print("[DEBUG] Saved to " + debug_path)
            except:
                pass
            
            return result_df
            
        except Exception as e:
            print("[ERROR] " + str(e))
            import traceback
            traceback.print_exc()
            return None

    def _is_cache_valid(self):
        if self.last_read_time is None:
            return False
        return datetime.now() - self.last_read_time < self.cache_duration

    def _reload_cache(self):
        self.cache = {}
        
        if not os.path.exists(self.data_dir):
            print("[WARNING] Data dir not found: " + self.data_dir)
            self.last_read_time = datetime.now()
            return
        
        files = [f for f in os.listdir(self.data_dir) 
                if f.endswith(('.xlsx', '.xls', '.xlsm'))]
        
        if not files:
            print("[WARNING] No Excel files")
            self.last_read_time = datetime.now()
            return
        
        for filename in files:
            fund_key = filename.rsplit('.', 1)[0]
            file_path = os.path.join(self.data_dir, filename)
            
            df = self._read_excel_file(file_path)
            if df is not None and len(df) > 0:
                self.cache[fund_key] = df
                print("[OK] Loaded " + fund_key)
            else:
                print("[ERROR] Failed " + fund_key)
        
        self.last_read_time = datetime.now()

    def get_fund_data(self, fund_key, sheet_name=None):
        if not self._is_cache_valid():
            self._reload_cache()
        
        if fund_key not in self.cache:
            file_path = get_fund_excel_path(fund_key)
            if file_path and os.path.exists(file_path):
                df = self._read_excel_file(file_path)
                if df is not None and len(df) > 0:
                    self.cache[fund_key] = df
                else:
                    return None
            else:
                return None
        
        return self.cache.get(fund_key)

    def get_all_funds(self):
        if not self._is_cache_valid():
            self._reload_cache()
        return self.cache

    def get_fund_list(self):
        if not self._is_cache_valid():
            self._reload_cache()
        return list(self.cache.keys())

    def reload_fund(self, fund_key):
        file_path = get_fund_excel_path(fund_key)
        if file_path and os.path.exists(file_path):
            df = self._read_excel_file(file_path)
            if df is not None and len(df) > 0:
                self.cache[fund_key] = df
                return True
        return False

    def clear_cache(self):
        self.cache = {}
        self.last_read_time = None
        print("[INFO] Cache cleared")