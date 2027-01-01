"""Download SCDOT's public road and project layers, slowly, one page at a time.
usage: fetch_roads.py <folder>   (about 100 requests, one second apart; finished pages are skipped on a re-run)"""
import json,pathlib,sys,time,urllib.parse,urllib.request
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
S='https://services1.arcgis.com/VaY7cY9pvUYUP1Lf/arcgis/rest/services/'
def get(path,**q):
    url=S+path+'?'+urllib.parse.urlencode({'f':'json',**q})
    for wait in(5,20,60,0):
        try:
            d=json.load(urllib.request.urlopen(url,timeout=90))
            if 'error' not in d: return d
            print(d['error'])
        except OSError as e: print(e)
        if wait: time.sleep(wait)
    sys.exit('gave up: '+url)
H='HIGHWAYS/FeatureServer/39/query';top=get(H,where='1=1',returnIdsOnly='true')['objectIds'];print(len(top),'segments')
F='OBJECTID,COUNTY_ID,ROUTE_TYPE,ROUTE_NUMB,ROUTE_AUX,BEG_MILEPO,END_MILEPO,ROUTE_LRS,FEATURE_TY,STREET_NAM,LADD1,LADD2,RADD1,RADD2,ZIPL,ZIPR,COMMUNEL,COMMUNER'
for a in range(0,max(top),2000):
    f=out/f'roads-{a:06}.json'
    if f.exists(): continue
    d=get(H,where=f'OBJECTID>{a} AND OBJECTID<={a+2000}',outFields=F,outSR=4326,geometryPrecision=5,maxAllowableOffset=0.00002)
    assert not d.get('exceededTransferLimit'),a
    f.write_text(json.dumps([{'a':x['attributes'],'g':(x.get('geometry')or{}).get('paths')} for x in d['features']],separators=(',',':')));time.sleep(1)
n=sum(len(json.loads(f.read_text())) for f in out.glob('roads-*.json'));print('saved',n);assert n==len(top)
P='LinearProgrammedProjects1/FeatureServer';lay=get(P)['layers'][0]['id'];rows=[];o=0
while 1:
    d=get(f'{P}/{lay}/query',where='1=1',outFields='*',returnGeometry='false',resultOffset=o,orderByFields='FID');rows+=[x['attributes'] for x in d['features']];o+=len(d['features']);time.sleep(1)
    if not d.get('exceededTransferLimit'): break
(out/'projects.json').write_text(json.dumps(rows));print('project rows',len(rows))
