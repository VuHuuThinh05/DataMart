"""Read-only check: benchmark output belongs to the currently published dataset."""
import json
from common import connect,EVIDENCE

def main():
    a=EVIDENCE/'bm01/summary.json';b=EVIDENCE/'bm02_bm03/summary.json'
    if not a.is_file() or not b.is_file():raise SystemExit('Missing benchmark reports. Run both benchmark scripts from the current project folder.')
    bm=json.loads(a.read_text());design=json.loads(b.read_text())
    with connect() as c:
        release=c.execute('SELECT version FROM mart.release').fetchone()[0]
    if bm.get('release')!=release:raise SystemExit('Data publication changed. Run benchmarks again for the current release.')
    if not bm.get('equal') or not design.get('equal_full_multiset') or not design.get('equal_query'):
        raise SystemExit('Benchmark equality check missing or failed; do not report performance conclusions.')
    print('PASS: BM01, BM02 and BM03 reports exist; equality gates passed; BM01 matches current release.')
    print('Results:',EVIDENCE)
if __name__=='__main__':main()
