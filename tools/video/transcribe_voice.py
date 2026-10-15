from pathlib import Path
import sys, json, time, hashlib

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '.work/voice_video'
sys.path.insert(0, str(ROOT / '.work/runtime/video-tools'))
from faster_whisper import WhisperModel
import av
import numpy as np

source = ROOT / 'media/voice_demo.mp3'
model = WhisperModel(str(ROOT / '.work/models/model-small'), device='cpu', compute_type='int8', cpu_threads=8)
with av.open(str(source)) as container:
    duration = container.duration / av.time_base
    resampler = av.AudioResampler(format='flt', layout='mono', rate=16000)
    chunks = [f.to_ndarray().reshape(-1) for frame in container.decode(audio=0) for f in resampler.resample(frame)]
    chunks.extend(f.to_ndarray().reshape(-1) for f in resampler.resample(None))
audio = np.concatenate(chunks)
t = time.monotonic()
segments, info = model.transcribe(audio, language='vi', beam_size=5, word_timestamps=True, vad_filter=False,
    initial_prompt='Quy hoạch động, Seam Carving, Dynamic Programming, pixel, bảng D, parent, năng lượng, tiền nhiệm, truy vết, GPT Sol, Astra.')
result = []
for s in segments:
    result.append({'start': s.start, 'end': s.end, 'text': s.text,
        'words': [{'start': w.start, 'end': w.end, 'word': w.word} for w in s.words]})
    print(f'{s.start:.2f}-{s.end:.2f} {s.text}', flush=True)
(OUT / 'transcript.json').write_text(json.dumps({'source': str(source), 'sourceSha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'duration': duration, 'segments': result}, ensure_ascii=False, indent=2), encoding='utf-8')
print('FINISHED seconds', time.monotonic()-t, flush=True)
