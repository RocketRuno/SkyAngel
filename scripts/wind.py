# Holt GFS-Höhenwind (NOAA, AWS Open Data) über Deutschland und schreibt wind.json
import urllib.request, json, sys, datetime as dt, pygrib, numpy as np, tempfile, os
B='https://noaa-gfs-bdp-pds.s3.amazonaws.com'
LV=[975,950,925,900,850,800,750,700]; FT=[1050,1770,2500,3240,4780,6390,8090,9880]
HRS=list(range(0,61,3)); SF={('VIS','surface'),('GUST','surface'),('HGT','surface'),('UGRD','10 m above ground'),('VGRD','10 m above ground'),('HGT','cloud ceiling')}; LA=(46.5,56.0); LO=(5.0,16.0)
def get(u,rng=None):
    import time
    for k in range(5):
        try:
            r=urllib.request.Request(u,headers={'Range':'bytes=%d-%s'%rng} if rng else {})
            return urllib.request.urlopen(r,timeout=60).read()
        except Exception as e:
            if k==4: raise
            time.sleep(3*(k+1))
def exists(u):
    try: urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=30); return True
    except Exception: return False
now=dt.datetime.now(dt.timezone.utc).replace(tzinfo=None); run=None
for k in range(0,8):
    c=now-dt.timedelta(hours=6*k); c=c.replace(hour=c.hour//6*6,minute=0,second=0,microsecond=0)
    p=f"{B}/gfs.{c:%Y%m%d}/{c:%H}/atmos/gfs.t{c:%H}z.pgrb2.0p50."
    if exists(p+'f060.idx'): run=c; break
if not run: sys.exit('kein GFS-Lauf gefunden')
lats=lons=None; data=[]; sf=[]
for h in HRS:
    idx=get(p+f'f{h:03d}.idx').decode().splitlines(); ent=[l.split(':') for l in idx]
    buf=b''
    for i,e in enumerate(ent):
        if (e[3] in('UGRD','VGRD') and e[4] in [f'{l} mb' for l in LV]) or ((e[3],e[4]) in SF and 'ave' not in e[5]):
            end=ent[i+1][1] if i+1<len(ent) else ''
            buf+=get(p+f'f{h:03d}',(int(e[1]),end and int(end)-1 or ''))
    f=tempfile.NamedTemporaryFile(delete=False);f.write(buf);f.close()
    g=pygrib.open(f.name); fld={}
    for m in g:
        v,la,lo=m.data(lat1=LA[0],lat2=LA[1],lon1=LO[0],lon2=LO[1])
        tl=m.typeOfLevel
        if tl=='isobaricInhPa': fld[(m.shortName,m.level)]=v*1.943844
        else: fld[(m.shortName,tl)]=np.ma.filled(np.ma.masked_invalid(np.ma.asarray(v,dtype=float)),np.nan)
        lats,lons=la,lo
    g.close(); os.unlink(f.name)
    row=[]
    for l in LV:
        u,v=fld[('u',l)],fld[('v',l)]
        row.append([np.round(u).astype(int).ravel().tolist(),np.round(v).astype(int).ravel().tolist()])
    data.append(row)
    ks=list(fld.keys())
    def gf(sn,tl):
        for k in ks:
            if k[0]==sn and k[1]==tl: return fld[k]
        raise KeyError((sn,tl,ks))
    elev=gf('orog','surface') if any(k[0]=='orog' for k in ks) else gf('h','surface')
    ce=gf('gh','cloudCeiling'); agl=ce-elev
    ceil=np.where(np.isfinite(agl)&(ce<15000),np.maximum(0,agl)*3.28084,-1)
    sf.append({'vis':np.round(np.nan_to_num(gf('vis','surface'),nan=-1)/100).astype(int).ravel().tolist(),
      'ceil':np.where(ceil<0,-1,np.round(ceil/10)).astype(int).ravel().tolist(),
      'gust':np.round(gf('gust','surface')*1.943844).astype(int).ravel().tolist(),
      'u':np.round(gf('10u','heightAboveGround')*1.943844).astype(int).ravel().tolist(),
      'v':np.round(gf('10v','heightAboveGround')*1.943844).astype(int).ravel().tolist()})
    if h==HRS[0]: print(ks,file=sys.stderr)
    print('f%03d'%h,file=sys.stderr)
la=lats[:,0].tolist(); lo=lons[0,:].tolist()
out={'src':'NOAA GFS 0,5°','run':run.strftime('%Y-%m-%dT%H:00Z'),'t0':int(run.replace(tzinfo=dt.timezone.utc).timestamp()*1000),
 'hrs':HRS,'sf':sf,'sfu':{'vis':'100 m','ceil':'10 ft AGL, -1 = keine','gust':'kt','u':'kt 10 m','v':'kt 10 m'},'lv':LV,'ft':FT,'lat':la,'lon':lo,'d':data,'made':dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).strftime('%Y-%m-%dT%H:%MZ')}
json.dump(out,open(sys.argv[1],'w'),separators=(',',':'))
print(run, len(la), len(lo))
