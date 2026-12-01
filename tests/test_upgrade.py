"""Exercise code-version upgrade and replay on the isolated integration fixture."""
import sys,os,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from common import ROOT,connect,EVIDENCE
from etl import run_pipeline
import etl
etl.EVIDENCE=ROOT/'evidence/tests/artifacts'
if os.getenv('MINIMART_TEST_ONLY')!='1':raise RuntimeError('Fixture-only upgrade test')
with connect() as c:
 assert c.execute('SELECT count(*) FROM dw.fact_sales').fetchone()[0]<100
 before=c.execute('SELECT count(*),sum(sales_value) FROM dw.fact_sales').fetchone()
 previous=c.execute('SELECT version FROM mart.release').fetchone()[0]
 c.execute("UPDATE audit.release_meta SET pipeline_version='older-fixture-version' WHERE version=%s",(previous,))
run=run_pipeline(ROOT/'fixtures/base',allow_rejects=True)
with connect() as c:
 assert c.execute('SELECT count(*),sum(sales_value) FROM dw.fact_sales').fetchone()==before
 version=c.execute('SELECT version FROM mart.release').fetchone()[0]
 assert version==run and version!=previous
 assert c.execute("SELECT bool_and(rule_version='rfm_v1') FROM mart.household_rfm").fetchone()[0]
again=run_pipeline(ROOT/'fixtures/base',allow_rejects=True)
with connect() as c:
 assert c.execute('SELECT version FROM mart.release').fetchone()[0]==version
 assert c.execute('SELECT status FROM audit.runs WHERE run_id=%s',(again,)).fetchone()[0]=='SKIPPED'
 engine=c.execute('SELECT version()').fetchone()[0]
p=EVIDENCE/'tests/upgrade.json';p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps({'passed':True,'engine':engine,'scope':'isolated fixture','checks':['old code version forces publication','facts unchanged','rfm_v1 metadata','replay skips and preserves release']},indent=2))
print(p.read_text())
