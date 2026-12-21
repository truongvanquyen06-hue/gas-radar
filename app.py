"""GUI(웹 화면) 및 메인 실행"""
import threading, webbrowser
from flask import Flask, jsonify, request, render_template_string
import config, processor

app = Flask(__name__)

PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>기름값 레이더</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
body{margin:0;font-family:'Malgun Gothic',sans-serif;background:#0f172a;color:#e2e8f0}
header{padding:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
h1{font-size:20px;margin:0 12px 0 0;color:#fbbf24}
select,input,button{padding:8px;border-radius:8px;border:0}
button{background:#fbbf24;font-weight:bold;cursor:pointer}
#stat{padding:0 12px 10px}main{display:flex;height:75vh}
#list{width:360px;overflow:auto}#map{flex:1}
.card{margin:8px;padding:12px;border-radius:12px;background:#1e293b;cursor:pointer}
.best{border:2px solid #fbbf24}.price{font-size:20px;color:#4ade80;float:right}
@media(max-width:700px){main{flex-direction:column;height:auto}#list{width:auto;max-height:45vh}#map{height:50vh;flex:none}}
</style>
<header><h1>⛽ 기름값 레이더</h1>
<select id="sido">{% for k,v in sido.items() %}<option value="{{k}}">{{v}}</option>{% endfor %}</select>
<select id="area"></select>
<select id="product">{% for k,v in products.items() %}<option value="{{k}}">{{v}}</option>{% endfor %}</select>
<input id="dong" placeholder="동 이름 (예: 역삼동)">
<select id="sort"><option value="price">가격 낮은순</option><option value="expensive">가격 높은순</option><option value="name">이름순</option></select>
<button id="go">최신 가격 가져오기</button></header>
<div id="stat"></div><main><div id="list"></div><div id="map"></div></main>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const map=L.map('map').setView([37.5,127],11), layer=L.layerGroup().addTo(map);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap'}).addTo(map);
async function api(u,o){const r=await fetch(u,o),d=await r.json();if(!r.ok){alert(d.error);throw d.error}return d}
async function areas(sel){const a=await api('/api/areas/'+$('sido').value);
 $('area').innerHTML=a.map(x=>`<option value="${esc(x.AREA_CD)}">${esc(x.AREA_NM)}</option>`).join('');if(sel)$('area').value=sel}
async function show(){
 const q=new URLSearchParams({area:$('area').value,product:$('product').value,dong:$('dong').value.trim(),sort:$('sort').value});
 const d=await api('/api/stations?'+q);layer.clearLayers();$('list').innerHTML='';const pts=[];
 $('stat').textContent=d.rows.length?`${d.rows.length}곳 · 평균 ${d.avg}원 · 최저 ${d.low}원 · 50L 주유 시 평균보다 ${d.save}원 절약 · 갱신 ${d.rows[0].updated}`:'저장된 데이터가 없습니다. [최신 가격 가져오기]를 누르세요.';
 d.rows.forEach(s=>{const best=s.price==d.low;
  const m=L.circleMarker([s.lat,s.lon],{radius:best?13:8,color:best?'#f59e0b':'#2563eb',fillOpacity:.85}).addTo(layer);
  m.bindPopup(`<b>${esc(s.name)}</b><br>${s.price}원`);m.on('click',()=>detail(s,m));pts.push([s.lat,s.lon]);
  const c=document.createElement('div');c.className='card'+(best?' best':'');
  c.innerHTML=`<span class="price">${s.price}원</span><b>${best?'🏆 ':''}${esc(s.name)}</b><br><small>${esc(s.address)}</small>`;
  c.onclick=()=>{map.setView([s.lat,s.lon],16);detail(s,m)};$('list').append(c)});
 if(pts.length)map.fitBounds(pts,{padding:[30,30]})}
async function detail(s,m){
 const d=await api('/api/detail/'+s.id),yn=v=>v=='Y'?'있음':'없음';
 const el=document.createElement('div');
 el.innerHTML=`<b>${esc(s.name)}</b><br>${esc(s.address)}<br>☎ ${esc(d.TEL||'-')}<br>세차장 ${yn(d.CAR_WASH_YN)} · 정비 ${yn(d.MAINT_YN)} · 편의점 ${yn(d.CVS_YN)}<br>영업시간: <input value="${esc(d.hours)}" placeholder="직접 입력"><button>저장</button><br><a target="_blank" href="https://map.kakao.com/link/to/${encodeURIComponent(s.name)},${s.lat},${s.lon}">길찾기</a>`;
 el.querySelector('button').onclick=async()=>{await api('/api/hours/'+s.id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({hours:el.querySelector('input').value})});alert('저장했습니다')};
 m.unbindPopup().bindPopup(el).openPopup()}
$('sido').onchange=async()=>{await areas();show()};
['area','product','sort'].forEach(i=>$(i).onchange=show);$('dong').oninput=show;
$('go').onclick=async()=>{$('go').disabled=true;try{await api('/api/refresh',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({area:$('area').value,product:$('product').value})});
 localStorage.last=JSON.stringify([$('sido').value,$('area').value,$('product').value]);await show()}finally{$('go').disabled=false}};
(async()=>{const l=JSON.parse(localStorage.last||'[]');if(l[0]){$('sido').value=l[0];$('product').value=l[2]}await areas(l[1]);show()})();
</script>"""

@app.errorhandler(RuntimeError)
def fail(e):
    return jsonify(error=str(e)), 502

@app.get("/")
def home():
    return render_template_string(PAGE, sido=config.SIDO, products=config.PRODUCTS)

@app.get("/api/areas/<sido>")
def areas(sido):
    return jsonify(processor.areas(sido))

@app.post("/api/refresh")
def refresh():
    processor.refresh(request.json["area"], request.json["product"])
    return jsonify(ok=True)

@app.get("/api/stations")
def stations():
    return jsonify(processor.stations(**request.args.to_dict()))

@app.get("/api/detail/<uid>")
def detail(uid):
    return jsonify(processor.detail(uid))

@app.post("/api/hours/<uid>")
def hours(uid):
    processor.save_hours(uid, request.json["hours"])
    return jsonify(ok=True)

if __name__ == "__main__":
    url = f"http://127.0.0.1:{config.PORT}"
    threading.Timer(1, webbrowser.open, [url]).start()
    print("실행 중:", url, "(이 창을 닫으면 종료)")
    app.run(port=config.PORT)
