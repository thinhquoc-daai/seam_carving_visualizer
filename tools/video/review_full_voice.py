"""Review locally synthesized speech with local ASR and measure audio coverage.

ASR is supporting evidence, not a verbatim subtitle generator or a listening test.
"""
from pathlib import Path
import sys,json,hashlib,argparse
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'.work/full_voice_brush_demo'
sys.path.insert(0,str(ROOT/'.work/runtime/video-tools'))
from faster_whisper import WhisperModel
import av,numpy as np
plan=json.loads((WORK/'speech-plan.json').read_text(encoding='utf-8'))
parser=argparse.ArgumentParser()
parser.add_argument('--sample',action='store_true')
args=parser.parse_args()
model=WhisperModel(str(ROOT/'.work/models/model-small'),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
reviews=[]
coverage=[]
for block in plan:
    if args.sample and block['id']!=0:continue
    file=WORK/f"speech-{block['id']:02}.wav"
    with av.open(str(file)) as c:
        resampler=av.AudioResampler(format='flt',layout='mono',rate=16000)
        chunks=[f.to_ndarray().reshape(-1) for frame in c.decode(audio=0) for f in resampler.resample(frame)]
        chunks.extend(f.to_ndarray().reshape(-1) for f in resampler.resample(None))
    audio=np.concatenate(chunks)
    rms=float(np.sqrt(np.mean(audio**2)))
    assert rms>.001,(file,rms)
    # Measure longest silent span, using 100 ms windows and a conservative threshold.
    windows=[float(np.sqrt(np.mean(audio[start:start+1600]**2))) for start in range(0,len(audio),1600)]
    run=longest=0
    for value in windows:
        run=run+1 if value<.001 else 0
        longest=max(longest,run)
    coverage.append({'id':block['id'],'rms':rms,'longestNearSilenceSeconds':longest*.1,'durationSeconds':len(audio)/16000})
    if not (block['label'].startswith(('Brush and eraser','Protection explanation')) or block['label'] in [
        'Original narration paragraph 1','DP write checkpoint 1','DP write checkpoint 3',
        'Endpoint and backtracking 2','Original narration paragraph 31']):continue
    segments,_=model.transcribe(audio,language='vi',beam_size=5,vad_filter=False)
    transcript=' '.join(s.text.strip() for s in segments)
    review={'id':block['id'],'label':block['label'],'expected':block['text'],'asr':transcript,
            'speechSha256':hashlib.sha256(file.read_bytes()).hexdigest()}
    reviews.append(review)
    print(json.dumps(review,ensure_ascii=False),flush=True)
result={'asrLocation':'Local Whisper small int8, local_files_only=True',
        'scope':'17 selected speech blocks including all six brush/eraser and six protection blocks; signal measured for all 49 blocks',
        'limitation':'ASR can misrecognize terminology; not a listening test or exact transcript',
        'reviews':reviews,'coverage':coverage}
(WORK/('sample-review.json' if args.sample else 'speech-review.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Reviewed',len(reviews),'blocks; measured',len(coverage),'audio blocks',flush=True)
