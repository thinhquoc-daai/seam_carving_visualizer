"""Check that every final-video block contains its exact generated voice audio."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'.work/full_voice_brush_demo'
sys.path.insert(0,str(ROOT/'.work/runtime/video-tools'))
import av,numpy as np

def pcm(file):
    with av.open(str(file)) as c:
        resampler=av.AudioResampler(format='flt',layout='mono',rate=8000)
        data=[f.to_ndarray().reshape(-1) for frame in c.decode(audio=0) for f in resampler.resample(frame)]
        data.extend(f.to_ndarray().reshape(-1) for f in resampler.resample(None))
    return np.concatenate(data)

path=ROOT/'docs/assets/full_voice_demo/validation.json'
validation=json.loads(path.read_text(encoding='utf-8'))
final=ROOT/'media/video_demo.mp4'
assert validation['videoSha256']==hashlib.sha256(final.read_bytes()).hexdigest()
audio=pcm(final)
checks=[]
for block in validation['timeline']:
    source=pcm(WORK/f"speech-{block['id']:02}.wav")
    offset=min(.5,len(source)/8000/4)
    template=source[round(offset*8000):round((offset+3)*8000)]
    at=round((block['start']+offset)*8000)
    left=max(0,at-1600);right=min(len(audio),at+len(template)+1600)
    window=audio[left:right]
    size=1<<(len(window)+len(template)-2).bit_length()
    # FFT convolution with reversed template computes all candidate offsets.
    conv=np.fft.irfft(np.fft.rfft(window,size)*np.fft.rfft(template[::-1],size),size)
    scores=conv[len(template)-1:len(window)]
    peak=int(np.argmax(scores))
    match=window[peak:peak+len(template)]
    correlation=float(np.dot(match,template)/np.sqrt(np.dot(match,match)*np.dot(template,template)))
    drift=(left+peak-at)/8000
    assert correlation>.8,(block['id'],correlation,drift)
    assert abs(drift)<.2,(block['id'],drift)
    checks.append({'id':block['id'],'correlation':correlation,'audioOffsetSeconds':drift})
validation['audioSourceCorrelation']={'method':'8000 Hz PCM; up to 3 s waveform per block, search ±200 ms',
    'status':'PASS','blocksChecked':len(checks),'minimumCorrelation':min(c['correlation'] for c in checks),
    'maximumAbsOffsetSeconds':max(abs(c['audioOffsetSeconds']) for c in checks),'checks':checks}
review=json.loads((WORK/'speech-review.json').read_text(encoding='utf-8'))
assert len(review['coverage'])==len(checks)==49
assert len(review['reviews'])==17
for item in review['reviews']:
    assert item['speechSha256']==next(b['speechSha256'] for b in validation['timeline'] if b['id']==item['id'])
validation['speechReview']={'method':'Local Whisper small; 17 selected blocks, including all six brush/eraser and six protection blocks',
    'status':'REVIEWED_WITH_ASR_LIMITATIONS','humanListeningReview':'NOT_PERFORMED',
    'limitation':'ASR may misrecognize words and collapse repeated coordinates; source narration remains canonical'}
path.write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
(path.parent/'speech-review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(validation['audioSourceCorrelation'],ensure_ascii=False),flush=True)
