"""Real PostgreSQL assertions; isolated temporary schema, rolled back, no demo writes."""
import sys,json,uuid,re
from pathlib import Path
from fractions import Fraction
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from common import ROOT,connect,EVIDENCE

def main():
 results=[]
 def check(name,ok):
  results.append({'check':name,'passed':bool(ok)})
  assert ok,name
 script=(ROOT/'sql/11_rfm_v1.sql').read_text()
 ns='rfm_test_'+uuid.uuid4().hex[:10]
 with connect() as c:
  c.execute('CREATE SCHEMA '+ns)
  c.execute(f'CREATE TABLE {ns}.basket(household_key bigint,basket_id text,day integer,sales_value numeric)')
  c.execute(f'CREATE TABLE {ns}.demographic_history(household_key bigint,has_demographics boolean,age_desc text,income_desc text,effective_from_day integer,effective_to_day integer)')
  for i in range(1,11):c.execute(f"INSERT INTO {ns}.demographic_history VALUES(%s,true,'age','income',0,NULL)",(i,))
  c.execute(f'UPDATE {ns}.demographic_history SET effective_to_day=600 WHERE household_key=1')
  c.execute(f"INSERT INTO {ns}.demographic_history VALUES(1,true,'age','new income',600,NULL)")
  rows=[(1,'a',711,10),(1,'b',347,0),(2,'c',711,10),(2,'d',347,0),
        (3,'e',346,20),(5,'f',711,0),(6,'g',350,5),
        (7,'h',600,10),(7,'i',601,10),(7,'j',602,10),
        (8,'k',710,50),(9,'l',347,2),(10,'m',700,50),(10,'n',701,0)]
  with c.cursor() as cur:cur.executemany(f'INSERT INTO {ns}.basket VALUES(%s,%s,%s,%s)',rows)
  c.execute(script.replace('mart.',ns+'.').replace('SCHEMA mart','SCHEMA '+ns))
  query=f'SELECT * FROM {ns}.rfm_at(711,365) ORDER BY household_id'
  a=c.execute(query).fetchall();names=[x.name for x in c.execute(query).description]
  d={x['household_id']:x for x in [dict(zip(names,row)) for row in a]}
  check('T14_one_row_per_stable_household_with_scd2',len(a)==10 and len(d)==10 and d[1]['income_desc']=='new income')
  check('window_inclusive_347_711',d[1]['frequency']==2 and d[1]['monetary']==10 and d[3]['frequency']==0)
  check('inactive_previous_purchase_and_never_bought',d[3]['last_purchase_day']==346 and d[4]['last_purchase_day'] is None and all(d[i]['segment']=='Inactive' and d[i]['recency'] is None and d[i]['monetary']==0 and all(d[i][k] is None for k in ['r_score','f_score','m_score']) for i in [3,4]))
  check('zero_value_baskets_retained',d[5]['frequency']==1 and d[5]['monetary']==0 and d[5]['segment']!='Inactive')
  active=[x for x in d.values() if x['frequency']>0]
  for field,score,desc in [('recency','r_score',True),('frequency','f_score',False),('monetary','m_score',False)]:
   vals=sorted([x[field] for x in active],reverse=desc)
   expected={v:min(5,1+int(5*Fraction(vals.index(v),len(vals)-1))) for v in vals}
   check('T15_percentile_ties_'+field,all(x[score]==expected[x[field]] for x in active))
  check('metadata',all(x['as_of_day']==711 and x['window_days']==365 and x['rule_version']=='rfm_v1' for x in d.values()))
  check('repeat_deterministic',a==c.execute(query).fetchall())
  c.execute(f'REFRESH MATERIALIZED VIEW {ns}.household_rfm')
  check('snapshot_matches_function',a==c.execute(f'SELECT * FROM {ns}.household_rfm ORDER BY household_id').fetchall())
  # Only household 9 and 1/2 transact on day 347; narrow cohort exercises ties.
  check('inactive_excluded_from_percentile',all(x['f_score']>=1 for x in active))
  check('historical_scd_attribute',c.execute(f'SELECT income_desc FROM {ns}.rfm_at(599,365) WHERE household_id=1').fetchone()[0]=='income')
  # Execute the production CASE over all 125 score combinations, compare independent ordered rules.
  case=re.search(r"CASE WHEN s.household_key IS NULL THEN 'Inactive'.*?END,",script,re.S).group(0)[:-1]
  actual=c.execute('SELECT r_score,f_score,m_score,'+case+' FROM (SELECT 1::bigint household_key,r r_score,f f_score,m m_score FROM generate_series(1,5) r CROSS JOIN generate_series(1,5) f CROSS JOIN generate_series(1,5) m) s').fetchall()
  def segment(r,f,m):
   if min(r,f,m)>=4:return 'Champions'
   if r>=3 and f>=4:return 'Loyal'
   if r>=4 and f==1:return 'New'
   if r>=3 and f>=2:return 'Potential'
   if r<=2 and f>=3:return 'At Risk'
   if r==1 and f<=2:return 'Lost'
   return 'Hibernating'
  check('all_125_score_combinations_and_priority',all(seg==segment(r,f,m) for r,f,m,seg in actual))
  engine=c.execute('SELECT version()').fetchone()[0]
  c.rollback()
 out=EVIDENCE/'tests/rfm_v1.json';out.parent.mkdir(parents=True,exist_ok=True)
 out.write_text(json.dumps({'engine':engine,'scope':'isolated SQL fixture, rollback','checks':results},ensure_ascii=False,indent=2))
 print(out.read_text())
if __name__=='__main__':main()
