import os
from pathlib import Path
import psycopg
ROOT=Path(__file__).resolve().parents[1]
def connect(prepare_threshold=None,**kwargs):
    return psycopg.connect(host=os.getenv('DB_HOST','127.0.0.1'),port=os.getenv('DB_PORT','55433'),dbname=os.getenv('DB_NAME','minimart'),user=os.getenv('DB_USER','minimart'),password=os.getenv('DB_PASSWORD','minimart_local_2026'),prepare_threshold=None,**kwargs)

EVIDENCE=Path(os.getenv("EVIDENCE_DIR",str(ROOT/"evidence")))

def runtime_info():
    """Record execution environment without assuming container limits equal host RAM."""
    import platform
    info={'os':platform.platform(),'python':platform.python_version(),'cpu_visible':os.cpu_count()}
    for key,path in [('cgroup_memory_max','/sys/fs/cgroup/memory.max'),('cgroup_cpu_max','/sys/fs/cgroup/cpu.max')]:
        p=Path(path)
        if p.exists():info[key]=p.read_text().strip()
    p=Path('/proc/meminfo')
    if p.exists():info['memtotal_visible']=next((x for x in p.read_text().splitlines() if x.startswith('MemTotal:')),None)
    return info
