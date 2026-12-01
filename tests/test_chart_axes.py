"""Regression: positive bar values must not produce a negative value axis."""
import ast,unittest
from pathlib import Path
from decimal import Decimal
import pandas as pd
import altair as alt
APP=Path(__file__).resolve().parents[1]/'dashboard/app.py'
class Capture:
 def altair_chart(self,chart,**kwargs):self.chart=chart.to_dict()
st=Capture();ns={'st':st,'pd':pd,'alt':alt,'Decimal':Decimal}
tree=ast.parse(APP.read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['frame','simple_bar']],type_ignores=[]),str(APP),'exec'),ns)
class AxisTests(unittest.TestCase):
 def test_positive_domain_starts_zero(self):
  ns['simple_bar']([{'store':312,'value':10},{'store':31782,'value':20}],'store','value')
  self.assertEqual(st.chart['encoding']['x']['scale']['domain'],[0,20])
  self.assertFalse(st.chart['encoding']['x']['scale']['nice'])
  self.assertEqual(st.chart['encoding']['y']['type'],'nominal')
 def test_real_negative_not_hidden(self):
  ns['simple_bar']([{'store':1,'value':-5},{'store':2,'value':20}],'store','value')
  self.assertEqual(st.chart['encoding']['x']['scale']['domain'],[-5,20])
 def test_all_zero_domain_valid(self):
  ns['simple_bar']([{'store':1,'value':0}],'store','value')
  self.assertEqual(st.chart['encoding']['x']['scale']['domain'],[0,1])
if __name__=='__main__':unittest.main()
