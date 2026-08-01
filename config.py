# app/config.py

class Config:
    SECRET_KEY = 'your-secret-key-here'
    
    # مسیرهای پروژه
    DATA_FOLDER = 'data'
    
    # لیست صندوق‌ها (برای توسعه راحت)
    # هر صندوق: نام، آدرس دانلود فایل اکسل، user-agent
    FUNDS = {
        "darik": {
            "name_persian": "دریک",
            "url": "http://etemaddarik.ir/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "afra": {
            "name_persian": "آفرا",
            "url": "https://afra.fund/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "separ": {
            "name_persian": "سپار",
            "url": "http://separ.ebb.ir/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "yaghoot": {
            "name_persian": "یاقوت",
            "url": "https://www.yaghootfund.ir/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "etemad": {
            "name_persian": "اعتماد",
            "url": "https://www.eap-fund.com/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "kara": {
            "name_persian": "کارا",
            "url": "https://kara.charismafunds.ir/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "kian": {
            "name_persian": "کیان",
            "url": "https://kianfunds1.ir/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "tadbir": {
            "name_persian": "تدبیر",
            "url": "https://paya.tadbirfunds.ir/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        },
        "etebar": {
            "name_persian": "اعتبار",
            "url": "http://etebaretf2.com/home/asset-structure",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        }
    }
    
    # ستون‌های جدول
    COLUMNS = [
        'تاریخ', 'ا.سهام', '% سهام', 'ا.اوراق', '% اوراق',
        'ا.صندوق', '% صندوق', 'ا.گواهی کالا', '% گواهی',
        'ا.سپرده', '% سپرده', 'ا.نقد', '% نقد', 'ا.سایر', '% سایر'
    ]
    
    # نوع داده‌های هر ستون (برای تبدیل صحیح)
    COLUMN_TYPES = {
        'تاریخ': str,
        'ا.سهام': float,
        '% سهام': float,
        'ا.اوراق': float,
        '% اوراق': float,
        'ا.صندوق': float,
        '% صندوق': float,
        'ا.گواهی کالا': float,
        '% گواهی': float,
        'ا.سپرده': float,
        '% سپرده': float,
        'ا.نقد': float,
        '% نقد': float,
        'ا.سایر': float,
        '% سایر': float
    }