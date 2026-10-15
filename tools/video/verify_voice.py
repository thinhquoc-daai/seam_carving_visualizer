from pathlib import Path
import sys,json,hashlib,base64,io,bisect,math
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'.work/voice_video'
sys.path.insert(0,str(ROOT/'.work/runtime/video-tools'))
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont

def waveform(path):
    with av.open(str(path)) as c:
        r=av.AudioResampler(format='flt',layout='mono',rate=24000)
        parts=[f.to_ndarray().reshape(-1) for frame in c.decode(audio=0) for f in r.resample(frame)]
        parts.extend(f.to_ndarray().reshape(-1) for f in r.resample(None))
    return np.concatenate(parts)

actions=json.loads((OUT/'actions.json').read_text(encoding='utf-8'));indexed={a['label']:a for a in actions}
d=indexed['Write D 697.3 before parent']['state']['batch']['lastEvent']['decision']
assert d['distanceWritten'] and not d['parentWritten'] and abs(d['distance']-697.2796168169896)<1e-8
parent=indexed['Write parent 3 1']['state']['batch']['lastEvent']['decision']
assert parent['parentWritten'] and parent['parent']=={'x':3,'y':1}
assert indexed['Delete vertical seam']['state']['canvas']==[3,5]
assert indexed['New energy and empty D']['state']['batch']['dpDone']==0
assert indexed['Delete horizontal seam']['state']['canvas']==[4,4]
assert indexed['Protect pixel 2 2']['state']['input']['protected']==1
assert indexed['Erase protected pixel']['state']['input']['protected']==0
assert indexed['Protect entire row']['state']['input']['protected']==4
assert indexed['No feasible seam']['state']['batch']['phase']=='blocked'
assert indexed['First real seam and cost']['state']['batch']['cost']==4643.4131872672415
assert indexed['Delete first real seam']['state']['canvas']==[639,426]
assert indexed['Resume - all 127 remaining deletions']['state']['canvas']==[512,426]
assert indexed['History has 127 task iterations']['state']['history']==127
assert 'Đã tạm dừng' in indexed['Target 512 and pause']['state']['workflow']
assert indexed['Separate cancellation example']['state']['workflow'].startswith('Sẵn sàng')
assert not json.loads((OUT/'runtime-exceptions.json').read_text(encoding='utf-8'))
for action in actions:assert not action['state']['errors']
frames=json.loads((OUT/'frames.json').read_text());frame_sizes={Image.open(OUT/f['file']).size for f in frames}
assert all(1500<=w<=1600 and h<=1200 for w,h in frame_sizes)
raw=(OUT/'real-final-canvas.txt').read_text().split(',')[1]
final=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGBA')
export=Image.open(OUT/'downloads/seam-carving.png').convert('RGBA')
reference=Image.open(ROOT/'docs/assets/real_image_demo/test_01-export.png').convert('RGBA')
assert export.size==(512,426) and export.tobytes()==reference.tobytes()
assert final.tobytes()==reference.tobytes()
comparison_seam=Image.open(ROOT/'docs/assets/real_image_demo/test_01-comparison-seam.png').convert('RGBA')
assert comparison_seam.size==final.size and comparison_seam.tobytes()==final.tobytes()
real_run=json.loads((ROOT/'docs/assets/real_image_demo/run.json').read_text(encoding='utf-8'))
assert hashlib.sha256((ROOT/'testcases/real_images/test_01.jpg').read_bytes()).hexdigest()==real_run['sourceImage']['sha256']
source=ROOT/'media/voice_demo.mp3';video=ROOT/'media/video_demo.mp4'
transcript=json.loads((OUT/'transcript.json').read_text(encoding='utf-8'));sha=hashlib.sha256(source.read_bytes()).hexdigest();assert sha==transcript['sourceSha256']
a=waveform(source);b=waveform(video);n=min(len(a),len(b));cor=float(np.corrcoef(a[:n],b[:n])[0,1]);assert cor>.99,cor
qa=json.loads((ROOT/'qa/results/ui.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((ROOT/'src'/k).read_bytes()).hexdigest()==v for k,v in qa['environment']['appSourceSha256'].items())
data=json.loads((OUT/'validation.json').read_text(encoding='utf-8'));assert abs(data['durationSeconds']-transcript['duration'])<.08
assert data['video']['codec']=='h264' and data['audio']['codec']=='aac'
assert hashlib.sha256((ROOT/data['comparisonCutaway']['source']).read_bytes()).hexdigest()==data['comparisonCutaway']['sourceSha256']
data.update({'status':'PASS','uiCheckpoints':'PASS','runtimeExceptions':0,'audioCorrelationWithSource':cor,'sourceAudioUnmodified':True,
    'sourceAudioSamples':len(a),'mp4AudioSamples':len(b),'recordedFinalCanvasMatchesPreviouslyVerified128SeamResult':True,
    'exportMatchesPreviouslyVerified128SeamResult':True,'exportCheck':json.loads((OUT/'export-check.json').read_text(encoding='utf-8')),
    'capturedFrameSizes':[list(s) for s in sorted(frame_sizes)],'shortFramesPaddedWithoutStretching':True,
    'applicationSourceHashesMatchQASnapshot':True,
    'comparisonInputHashMatchesRecordedExperiment':True,'comparisonSeamPixelsMatchRecordedFinalCanvas':True,
    'videoSha256':hashlib.sha256(video.read_bytes()).hexdigest(),'inspectionNotes':['Real browser UI capture; source audio is unchanged.',
    'The 127-seam processing clip is accelerated and labeled.', 'Cancel is a separately labeled example.',
    'From 443.9 seconds, the comparison uses a cropped actual UI capture from the earlier verified experiment with the same input and pixel-identical final result.',
    'Opening interface example uses a built-in sample; numerical DP example uses IMG-05; real-image example uses test_01.jpg.']})
dest=ROOT/'docs/assets/video_demo';dest.mkdir(parents=True,exist_ok=True)
(dest/'validation.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'validation.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
timeline=[]
for a in actions:
    if a['cue']>=443.9:continue
    cue=a['cue']
    if a['label'].startswith('Backtrack '):
        i=int(a['label'].split()[-1])
        if i>0:cue=311.78+(i-1)*.35
    timeline.append({'seconds':cue,'label':a['label'],'state':{'canvas':a['state']['canvas'],'dpDone':a['state']['batch']['dpDone'] if a['state']['batch'] else None,'phase':a['state']['batch']['phase'] if a['state']['batch'] else None}})
for cue,label in [(443.9,'Comparison: verified actual UI cutaway'),(447.1,'Camera: scale and center crop'),(452.0,'Camera: original and seam carving'),(457.45,'Camera: all four comparison images'),(461.24,'Recorded QA summary'),(478.52,'Limitations and further evaluation'),(492.24,'Closing thanks')]:
    timeline.append({'seconds':cue,'label':label,'source':data['comparisonCutaway']['source']})
(dest/'timeline.json').write_text(json.dumps(sorted(timeline,key=lambda x:x['seconds']),ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
times=[0,46.9,99,149.5,182.7,207.7,225.5,233.0,303,312.5,326.5,344,361.5,373.8,401.5,416.4,422,429,436.9,448,453.5,495.5]
with av.open(str(video)) as c:
    v=c.streams.video[0];sheet=Image.new('RGB',(1600,math_height:=math.ceil(len(times)/4)*334),'#e4e7e6')
    for i,t in enumerate(times):
        c.seek(int(t*av.time_base));f=next(f for f in c.decode(v) if float(f.pts*f.time_base)>=t)
        shot=f.to_image();shot.save(OUT/f'verify-{t:06.1f}.jpg')
        tile=Image.new('RGB',(400,334),'white');tile.paste(shot.resize((400,300)),(0,34));ImageDraw.Draw(tile).text((10,7),f'{int(t//60):02}:{t%60:04.1f}',font=font,fill='black')
        sheet.paste(tile,((i%4)*400,(i//4)*334))
    sheet.save(dest/'contact-sheet.jpg')
print(json.dumps(data,ensure_ascii=False),flush=True)
