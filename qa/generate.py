"""Deterministic materialized inputs and independent expected values."""
from pathlib import Path
import hashlib,json,struct,zlib,io
from PIL import Image
from reference import energy,orient,solve,remove
from paths import TESTCASES
ROOT=Path(__file__).resolve().parents[1];OUT=TESTCASES
for name in ['data','images','masks','expected','invalid']:(OUT/name).mkdir(parents=True,exist_ok=True)
def save(path,data):
    path=OUT/path;path.write_bytes(data);return {'path':'testcases/'+path.relative_to(OUT).as_posix(),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
def json_bytes(data):return (json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
def png(w,h,data,channels=4):
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    rows=b''.join(b'\0'+bytes(data[y*w*channels:(y+1)*w*channels]) for y in range(h))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if channels==4 else 0,0,0,0))+chunk(b'IDAT',zlib.compress(rows,9))+chunk(b'IEND',b'')
def raster(w,h,pattern,seed):
    state=seed;data=bytearray()
    for y in range(h):
        for x in range(w):
            if pattern=='noise':
                rgb=[]
                for _ in range(3):state=(1664525*state+1013904223)&0xffffffff;rgb.append(state>>24)
            elif pattern=='uniform':rgb=[80,120,160]
            elif pattern=='checker':rgb=[240,220,20] if (x//3+y//3)%2 else [20,40,220]
            elif pattern=='stripes':rgb=[(x%11)*23,(y%7)*35,((x+y)%13)*19]
            elif pattern=='object':rgb=[220,50,50] if w//3<=x<2*w//3 and h//4<=y<3*h//4 else [30+y*150//max(1,h-1),90,140]
            else:rgb=[x*255//max(1,w-1),y*255//max(1,h-1),(x+y)*255//max(1,w+h-2)]
            data.extend([*rgb,0 if pattern=='alpha' and (x+y)%2 else 255])
    return bytes(data)
cases=[]
def add(cid,w,h,pattern='gradient',maskkind='none',seed=112,values=None,group='small',rounds=1,manual=None):
    rgba=raster(w,h,pattern,seed);mask=bytearray(w*h)
    for y in range(h):
        for x in range(w):
            if maskkind=='full' or maskkind=='row' and y==h//2 or maskkind=='column' and x==w//2 or maskkind=='center' and w//3<=x<2*w//3 and h//4<=y<3*h//4 or maskkind=='corridor' and x!=min(w-1,y):mask[y*w+x]=1
    e=list(values) if values is not None else energy(w,h,rgba)
    files={'rgba':save(f'data/{cid}.rgba',rgba),'mask':save(f'data/{cid}.mask',bytes(mask)),
           'image':save(f'images/{cid}.png',png(w,h,rgba)), 'maskImage':save(f'masks/{cid}.png',png(w,h,bytes(255 if v else 0 for v in mask),1))}
    if values is not None:files['energy']=save(f'data/{cid}.energy.json',json_bytes(e))
    expected={};exhaustive=w<=6 and h<=6
    for direction in ['vertical','horizontal']:
        oriented,ow,oh=orient(e,w,h,direction);omask,_,_=orient(mask,w,h,direction);solved=solve(ow,oh,oriented,omask,exhaustive)
        packed=struct.pack('<'+'d'*len(e),*e)+struct.pack('<'+'d'*len(e),*solved['distance'])+struct.pack('<'+'i'*len(e),*solved['parent'])
        blob=save(f'expected/{cid}-{direction}.oracle.zlib',zlib.compress(packed,9))
        info={'cost':solved['cost'],'seam':solved['seam'],'oracle':'exhaustive-paths' if exhaustive else 'python-recurrence','arrays':blob,'rounds':[]}
        cw,ch,cd,cm=w,h,rgba,bytes(mask)
        for _ in range(rounds if values is None else 0):
            ce=energy(cw,ch,cd);oe,ow,oh=orient(ce,cw,ch,direction);mm,_,_=orient(cm,cw,ch,direction);one=solve(ow,oh,oe,mm,cw<=6 and ch<=6)
            if one['seam'] is None or (cw if direction=='vertical' else ch)<=1:break
            cw,ch,cd,cm=remove(cw,ch,cd,cm,one['seam'],direction)
            info['rounds'].append({'width':cw,'height':ch,'cost':one['cost'],'seam':one['seam'],'rgbaSha256':hashlib.sha256(cd).hexdigest(),'maskSha256':hashlib.sha256(cm).hexdigest()})
        expected[direction]=info
    if manual:
        for direction,wanted in manual.items():assert expected[direction]['cost']==wanted['cost'] and expected[direction]['seam']==wanted['seam'],(cid,direction)
    summary={'width':w,'height':h,'directions':expected}
    if exhaustive:summary['energy']=e
    files['expected']=save(f'expected/{cid}.json',json_bytes(summary))
    cases.append({'id':cid,'group':group,'kind':'energy-grid' if values is not None else 'raster','width':w,'height':h,'pattern':pattern,'mask':maskkind,'seed':seed,'files':files,'manualExpected':manual})

add('DP-01',3,3,values=[1]*9,manual={'vertical':{'cost':3,'seam':[0,0,0]},'horizontal':{'cost':3,'seam':[0,0,0]}})
add('DP-02',4,4,values=[1,90,90,90,90,1,90,90,90,90,1,90,90,90,90,1],manual={'vertical':{'cost':4,'seam':[0,1,2,3]},'horizontal':{'cost':4,'seam':[0,1,2,3]}})
add('DP-03',3,3,values=[0]*9,manual={'vertical':{'cost':0,'seam':[0,0,0]}})
add('DP-04',5,5,maskkind='corridor',values=[2]*25,manual={'vertical':{'cost':10,'seam':[0,1,2,3,4]}})
add('DP-05',4,4,maskkind='row',values=[1]*16,manual={'vertical':{'cost':None,'seam':None}})
add('DP-06',4,4,maskkind='full',values=[1]*16,manual={'vertical':{'cost':None,'seam':None},'horizontal':{'cost':None,'seam':None}})
for cid,w,h,p,m in [
 ('IMG-01',1,1,'uniform','none'),('IMG-02',1,5,'gradient','none'),('IMG-03',5,1,'gradient','none'),
 ('IMG-04',3,3,'gradient','none'),('IMG-05',4,5,'noise','none'),('IMG-06',5,4,'alpha','none'),
 ('IMG-07',5,5,'object','center'),('IMG-08',4,4,'noise','row'),('IMG-09',4,4,'noise','column'),('IMG-10',3,3,'noise','full'),
 ('IMG-11',16,12,'checker','none'),('IMG-12',64,48,'stripes','none'),('IMG-13',128,96,'object','center'),
 ('IMG-14',256,192,'noise','none'),('IMG-15',640,400,'object','center'),('IMG-16',640,640,'noise','none')]:
    add(cid,w,h,p,m,seed=112+int(cid[-2:]),group='small' if max(w,h)<=6 else 'large' if max(w,h)>=256 else 'medium',rounds=3)
for n in [32,64,128,256]:add(f'PERF-{n}',n,n,'noise',seed=112,group='performance',rounds=0)
ui_files={'rescale':save('images/UI-RESCALE.png',png(800,600,raster(800,600,'object',112)))}
jpeg=io.BytesIO();Image.frombytes('RGBA',(5,4),raster(5,4,'gradient',112)).convert('RGB').save(jpeg,format='JPEG',quality=90,subsampling=0)
ui_files['jpeg']=save('images/UI-JPEG.jpg',jpeg.getvalue())
invalid=[
 {'id':'INV-01','operation':'grid','width':0,'height':2,'energy':[],'mask':[],'reason':'zero width'},
 {'id':'INV-02','operation':'grid','width':2,'height':2,'energy':[1,2,3],'mask':[0]*4,'reason':'energy length'},
 {'id':'INV-03','operation':'grid','width':2,'height':2,'energy':[1]*4,'mask':[0]*3,'reason':'mask length'},
 {'id':'INV-04','operation':'remove','case':'IMG-04','seam':[0,0],'reason':'wrong seam length'},
 {'id':'INV-05','operation':'remove','case':'IMG-04','seam':[0,3,0],'reason':'out of range'},
 {'id':'INV-06','operation':'remove','case':'IMG-04','seam':[0,2,0],'reason':'disconnected seam'},
 {'id':'INV-07','operation':'remove','case':'IMG-04','seam':[0,0.5,0],'reason':'fractional coordinate'},
 {'id':'INV-08','operation':'remove','case':'IMG-10','seam':[0,0,0],'reason':'protected seam'},
 {'id':'INV-09','operation':'remove','case':'IMG-02','seam':[0]*5,'reason':'cannot remove last column'}]
for name,data in [('unsupported.txt',b'not an image'),('corrupt.png',b'\x89PNG\r\n\x1a\ninvalid')]:ui_files[name]=save(f'invalid/{name}',data)
ui_files['oversize']=save('invalid/oversize.png',png(1,1,bytes([0,0,0,255]))+b'\0'*(12*1024*1024+1))
manifest={'schemaVersion':1,'seedPolicy':'LCG uint32: state=1664525*state+1013904223; byte=state>>24','energyBoundary':'wrap RGB gradient; alpha ignored','tiePolicy':'leftmost predecessor and endpoint; reversed-path lexicographic tie','cases':cases,'invalid':invalid,'uiFiles':ui_files}
save('manifest.json',json_bytes(manifest))
print(json.dumps({'datasets':len(cases),'directional_cases':len(cases)*2,'invalid_core_cases':len(invalid),'output':str(OUT)},ensure_ascii=False))
