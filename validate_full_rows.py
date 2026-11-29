from pathlib import Path
import csv,json,hashlib,collections,shutil,datetime
import duckdb,requests
root=Path(__file__).resolve().parent;plan=json.loads((root/'plan.json').read_text());out=root/'evidence';out.mkdir(exist_ok=True);results=[]
assert (root/'build/BUILD_COMPLETE.json').exists()
c=duckdb.connect(str(root/'build/cms_dmepos.staging.duckdb'),read_only=True,config={'threads':'1','memory_limit':'256MiB','max_temp_directory_size':'0B'})
def q(s):return '"'+s.replace('"','""')+'"'
def digest(row):return hashlib.sha256(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode()).digest()
for item in plan['files']:
 p=root/'build/raw'/(item['table']+'.csv');receipt=json.loads((root/'build/receipts'/(item['table']+'.json')).read_text());assert p.stat().st_size==item['bytes']==receipt['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==receipt['sha256']
 with p.open(encoding='utf-8-sig',newline='') as f:
  rdr=csv.reader(f);header=next(rdr);raw=collections.Counter();blanks=collections.Counter();source_n=0
  for row in rdr:
   assert len(row)==len(header);raw[digest(row)]+=1;source_n+=1
   for k,v in zip(header,row):
    if v=='':blanks[k]+=1
 cols=[r[0] for r in c.execute('describe '+q(item['table'])).fetchall()];assert cols==header+['source_year','source_dataset_id']
 actual=collections.Counter();cursor=c.execute('select '+','.join(map(q,header))+' from '+q(item['table']))
 while batch:=cursor.fetchmany(5000):actual.update(digest(list(row)) for row in batch)
 assert actual==raw,'Full row multiset mismatch'
 provenance=c.execute('select distinct source_year,source_dataset_id from '+q(item['table'])).fetchall();assert provenance==[(item['year'],item['api_id'])]
 api='https://data.cms.gov/data-api/v1/dataset/'+item['api_id']+'/data';r=requests.get(api+'/stats',timeout=45);r.raise_for_status();stats=r.json();assert stats['total_rows']==source_n==item['rows']
 params={'offset':source_n//2,'size':3};r=requests.get(api,params=params,timeout=45);r.raise_for_status();sample=r.json();assert len(sample)==3
 for row in sample:
  shared=[k for k in row if k in header];assert len(shared)==len(header)
  where=' AND '.join(q(k)+' IS NOT DISTINCT FROM ?' for k in shared)
  assert c.execute('select count(*) from '+q(item['table'])+' where '+where,[row[k] if row[k] is not None else '' for k in shared]).fetchone()[0]==1
 keys=['Rfrg_Prvdr_Geo_Lvl','Rfrg_Prvdr_Geo_Cd','HCPCS_Cd','Suplr_Rentl_Ind'];dup=c.execute('select count(*) from (select '+','.join(map(q,keys))+' from '+q(item['table'])+' group by all having count(*)>1)').fetchone()[0];assert dup==0
 geo=c.execute('select Rfrg_Prvdr_Geo_Lvl,count(*) from '+q(item['table'])+' group by 1 order by 1').fetchall();rent=c.execute('select distinct Suplr_Rentl_Ind from '+q(item['table'])+' order by 1').fetchall()
 nnull=c.execute('select '+','.join('count(*) filter (where '+q(k)+' is null)' for k in header)+' from '+q(item['table'])).fetchone();assert not any(nnull),'Unexpected NULL coercion'
 results.append(dict(year=item['year'],table=item['table'],rows=source_n,bytes=item['bytes'],sha256=receipt['sha256'],full_row_multiset_equal=True,unique_grain=keys,duplicate_grains=dup,empty_source_cells=dict(blanks),geography_counts=geo,rental_values=rent,api_middle_sample=sample,api_stats=stats,columns=header));print(item['year'],source_n,'full source equality + API + unique grain passed',flush=True)
assert c.execute('select count(*) from geography_and_service').fetchone()[0]==sum(x['rows'] for x in results)==453689
assert c.execute('select min(source_year),max(source_year),count(distinct source_year) from geography_and_service').fetchone()==(2014,2024,11)
c.close();record=dict(status='passed',checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation='Independent Python csv parser and complete per-vintage SHA256 row-multiset equality against DuckDB, fresh CMS API counts and three middle-file records per year, key uniqueness and no NULL coercion',years=results,total_rows=sum(x['rows'] for x in results),free_bytes=shutil.disk_usage(root).free)
(out/'validation.json').write_text(json.dumps(record,indent=2));print('PASS all 11 complete editions')
