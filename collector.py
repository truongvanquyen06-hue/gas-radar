"""오피넷 API 데이터 수집"""
import requests
import config

def call(endpoint, **params):
    if not config.API_KEY:
        raise RuntimeError("API 키가 없습니다. key.txt 또는 OPINET_KEY를 설정하세요.")
    params.update(out="json", code=config.API_KEY, certkey=config.API_KEY)
    try:
        r = requests.get(config.API_URL + endpoint, params=params, timeout=10)
        r.raise_for_status()
        rows = r.json()["RESULT"]["OIL"]
    except (requests.RequestException, ValueError, KeyError):
        # 원본 오류에는 키가 포함된 URL이 있어 숨김
        raise RuntimeError("오피넷 호출 실패 (인터넷/API 키 확인)") from None
    return rows if isinstance(rows, list) else [rows]

def sigungu(sido):
    return call("areaCode.do", area=sido)

def cheapest(area, product):
    return call("lowTop10.do", area=area, prodcd=product, cnt=20)

def detail(uid):
    rows = call("detailById.do", id=uid)
    return rows[0] if rows else {}
