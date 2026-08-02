# config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
EXCEL_FILE_PATH = os.path.join(DATA_DIR, 'funds_data.xlsx')

CACHE_DURATION_MINUTES = 5

FUNDS = {
    "darik": {
        "name_persian": "دریک",
        "url": "http://etemaddarik.ir/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "http://etemaddarik.ir/home/asset-structure"
    },
    "afra": {
        "name_persian": "آفرا",
        "url": "https://afra.fund/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "https://afra.fund/home/asset-structure"
    },
    "separ": {
        "name_persian": "سپار",
        "url": "http://separ.ebb.ir/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "http://separ.ebb.ir/home/asset-structure"
    },
    "yaghoot": {
        "name_persian": "یاقوت",
        "url": "https://www.yaghootfund.ir/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "https://www.yaghootfund.ir/home/asset-structure"
    },
    "etemad": {
        "name_persian": "اعتماد",
        "url": "https://www.eap-fund.com/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "https://www.eap-fund.com/home/asset-structure"
    },
    "kara": {
        "name_persian": "کارا",
        "url": "https://kara.charismafunds.ir/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "https://kara.charismafunds.ir/home/asset-structure"
    },
    "kian": {
        "name_persian": "کیان",
        "url": "https://kianfunds1.ir/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "https://kianfunds1.ir/home/asset-structure"
    },
    "tadbir": {
        "name_persian": "تدبیر",
        "url": "https://paya.tadbirfunds.ir/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "https://paya.tadbirfunds.ir/home/asset-structure"
    },
    "etebar": {
        "name_persian": "اعتبار",
        "url": "http://etebaretf2.com/home/asset-structure",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "download_link": "http://etebaretf2.com/home/asset-structure"
    }
}

ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'xlsm'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024