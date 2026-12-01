"""Streamlit AppTest uses a running published test DB; optional development dependency streamlit."""
import os,json
from pathlib import Path
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('EVIDENCE_DIR',str(ROOT/'evidence'))
a=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=60).run()
results=[]
for page in ['Bán hàng','Khách hàng theo hộ gia đình','Chương trình ưu đãi','Sản phẩm và quảng cáo','Chất lượng dữ liệu','Sơ đồ kho dữ liệu','Lịch sử cập nhật dữ liệu','Đo tốc độ truy vấn']:
 a.sidebar.radio[0].set_value(page).run()
 errors=[x.message for x in a.exception]
 results.append({'page':page,'passed':not errors,'errors':errors})
 if errors:break
if all(x['passed'] for x in results):
 a.sidebar.radio[0].set_value('Khách hàng theo hộ gia đình').run()
 results.append({'page':'RFM published rfm_v1','passed':not a.exception,'errors':[x.message for x in a.exception]})
 a.sidebar.radio[0].set_value('Bán hàng').run();a.sidebar.text_input[0].set_value('999999999').run()
 results.append({'page':'Empty product filter','passed':not a.exception and bool(a.info),'errors':[x.message for x in a.exception]})
out=ROOT/'evidence/tests/ui.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(results,ensure_ascii=False,indent=2));print(out.read_text())
if not all(x['passed'] for x in results):raise SystemExit(1)
