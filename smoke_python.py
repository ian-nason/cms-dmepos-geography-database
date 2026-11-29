from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'evidence';OUT.mkdir(exist_ok=True)
def dump(name,obj):(OUT/name).write_text(json.dumps(obj,indent=2,default=str))
import datapond,datapond.registry as registry,importlib.metadata
mode=sys.argv[1];registry.CACHE_DIR=OUT/('cms-python-'+mode);registry.CACHE_DIR.mkdir(exist_ok=True);registry.CACHE_FILE=registry.CACHE_DIR/'registry.json'
if mode!='live':registry.CACHE_FILE.write_bytes((ROOT/('cms-'+mode+'-candidate.json')).read_bytes())
else:registry.get_registry(refresh=True)
d=registry.get_database('cms-dmepos-geography');c=datapond.connect('cms-dmepos-geography',quiet=True);c.execute("set threads=1;set memory_limit='128MiB';set max_temp_directory_size='0B'")
meta=c.execute('select table_name,row_count from _metadata').fetchall();checks={t:c.execute('select count(*) from "'+t+'"').fetchone()[0] for t,n in meta};assert len(checks)==11 and sum(checks.values())==453689;assert checks['geography_and_service_2024']==40440
assert all(checks[t]==n for t,n in meta)
assert c.execute("select count(*) from geography_and_service_2024 where Tot_Suplr_Benes=''").fetchone()[0]==4996
assert c.execute('select count(*) from geography_and_service').fetchone()[0]==453689
sample=c.execute("SELECT Rfrg_Prvdr_Geo_Desc, HCPCS_Cd, Suplr_Rentl_Ind, Tot_Suplr_Benes, Tot_Suplr_Srvcs FROM geography_and_service_2024 WHERE Rfrg_Prvdr_Geo_Lvl='State' AND Rfrg_Prvdr_Geo_Cd='01' ORDER BY HCPCS_Cd, Suplr_Rentl_Ind LIMIT 5").fetchall();assert len(sample)==5;c.close()
dump('cms-'+mode+'-python.json',dict(status='passed',mode=mode,version=importlib.metadata.version('datapond'),attach_url=d['attach_url'],counts=checks,sample=sample));print('CMS',mode,'Python passed')
