"""데이터 가공, SQLite 저장, 분석"""
import json, sqlite3, time
from contextlib import closing
from pyproj import Transformer
import collector, config

to_wgs = Transformer.from_crs(config.KATEC, "EPSG:4326", always_xy=True)

def query(sql, args=()):
    with closing(sqlite3.connect(config.DB_PATH)) as con, con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute(sql, args).fetchall()]

query("""CREATE TABLE IF NOT EXISTS station(area TEXT, product TEXT, id TEXT, name TEXT,
         price REAL, address TEXT, jibun TEXT, lat REAL, lon REAL, updated TEXT,
         PRIMARY KEY(area, product, id))""")
query("CREATE TABLE IF NOT EXISTS memo(id TEXT PRIMARY KEY, hours TEXT)")
query("CREATE TABLE IF NOT EXISTS cache(key TEXT PRIMARY KEY, value TEXT)")

def put(key, value):
    query("REPLACE INTO cache VALUES(?,?)", (key, json.dumps(value, ensure_ascii=False)))

def get(key):
    rows = query("SELECT value FROM cache WHERE key=?", (key,))
    return json.loads(rows[0]["value"]) if rows else None

def areas(sido):
    data = get("area" + sido)
    if not data:
        data = collector.sigungu(sido)
        if data:
            put("area" + sido, data)
    return data

def refresh(area, product):
    rows = collector.cheapest(area, product)
    if not rows:
        raise RuntimeError("조회 결과가 없어 저장된 데이터를 유지합니다.")
    now = time.strftime("%Y-%m-%d %H:%M")
    query("DELETE FROM station WHERE area=? AND product=?", (area, product))
    for r in rows:
        lon, lat = to_wgs.transform(float(r["GIS_X_COOR"]), float(r["GIS_Y_COOR"]))
        query("REPLACE INTO station VALUES(?,?,?,?,?,?,?,?,?,?)",
              (area, product, r["UNI_ID"], r["OS_NM"], float(r["PRICE"]),
               r.get("NEW_ADR") or r.get("VAN_ADR", ""), r.get("VAN_ADR", ""), lat, lon, now))

def stations(area, product, dong="", sort="price"):
    order = {"price": "price, name", "name": "name", "expensive": "price DESC"}.get(sort, "price")
    rows = query(f"SELECT * FROM station WHERE area=? AND product=? AND (jibun LIKE ? OR address LIKE ?) ORDER BY {order}",
                 (area, product, f"%{dong}%", f"%{dong}%"))
    avg = round(sum(r["price"] for r in rows) / len(rows)) if rows else 0
    low = min((r["price"] for r in rows), default=0)
    return {"rows": rows, "avg": avg, "low": low, "save": round((avg - low) * 50)}

def detail(uid):
    data = get("detail" + uid)
    if not data:
        data = collector.detail(uid)
        if data:
            put("detail" + uid, data)
    memo = query("SELECT hours FROM memo WHERE id=?", (uid,))
    return {**data, "hours": memo[0]["hours"] if memo else ""}

def save_hours(uid, hours):
    query("REPLACE INTO memo VALUES(?,?)", (uid, hours[:100]))
