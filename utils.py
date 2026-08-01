# utils.py
from config import Config


def get_persian_name(fund_name):
    """برگرداندن نام فارسی صندوق"""
    fund_info = Config.FUNDS.get(fund_name, {})
    return fund_info.get('name_persian', fund_name)


def format_number(num, decimals=0):
    """فرمت کردن اعداد با جداکننده هزارگان"""
    if num is None:
        return '-'
    try:
        if decimals == 0:
            return f"{int(num):,}"
        else:
            return f"{num:,.{decimals}f}"
    except:
        return str(num)


def get_columns_for_display():
    """دریافت ستون‌ها برای نمایش با فرمت مناسب"""
    return Config.COLUMNS