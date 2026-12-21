"""설정: API 키, 경로, 상수"""
import os, sys

FROZEN = getattr(sys, "frozen", False)
BASE_DIR = os.path.dirname(sys.executable if FROZEN else os.path.abspath(__file__))
RES_DIR = getattr(sys, "_MEIPASS", BASE_DIR)
DB_PATH = os.path.join(BASE_DIR, "gas.db")

def load_key():
    if os.getenv("OPINET_KEY"):
        return os.getenv("OPINET_KEY").strip()
    path = os.path.join(RES_DIR, "key.txt")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:
            return f.read().strip()
    return ""

API_KEY = load_key()
API_URL = "https://www.opinet.co.kr/api/"
PRODUCTS = {"B027": "휘발유", "D047": "경유", "B034": "고급휘발유", "K015": "LPG"}
SIDO = {"01":"서울","02":"경기","03":"강원","04":"충북","05":"충남","06":"전북","07":"전남",
        "08":"경북","09":"경남","10":"부산","11":"제주","14":"대구","15":"인천",
        "16":"광주","17":"대전","18":"울산","19":"세종"}
KATEC = ("+proj=tmerc +lat_0=38 +lon_0=128 +k=0.9999 +x_0=400000 +y_0=600000 "
         "+ellps=bessel +units=m +towgs84=-115.80,474.99,674.11,1.16,-2.31,-1.63,6.43 +no_defs")
PORT = int(os.getenv("PORT", "5000"))
