"""Create a consistently narrated demo, aligning each speech block to real footage.

Speech is synthesized with one standard Vietnamese voice, not a cloned voice.
Original footage/narration is archived and never used as a fake algorithm trace.
"""
from pathlib import Path
import argparse, hashlib, json, math, shutil, subprocess, sys, wave, os, socket

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'.work/full_voice_brush_demo'
WORK.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'.work/runtime/video-tools'))
import imageio_ffmpeg, av

MODEL=ROOT/'.work/models/piper-vi/vi_VN-vais1000-medium.onnx'
SOURCE=ROOT/'.work/protection_video/video_demo_before_protection.mp4'
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
parser=argparse.ArgumentParser()
parser.add_argument('--prepare-only',action='store_true')
parser.add_argument('--tts-only',action='store_true')
parser.add_argument('--engine',choices=['vieneu','piper'],default='vieneu')
args=parser.parse_args()
VOICE='VieNeu v3 Turbo — Hải Đăng' if args.engine=='vieneu' else 'Piper vi_VN-vais1000-medium'

paragraphs=[p.strip() for p in (ROOT/'media/thuyet_minh_bo_sung.md').read_text(encoding='utf-8').split('\n\n') if p.strip()]
assert len(paragraphs)==31
boundaries=[0,18.7,26.48,45.34,57.12,83.74,96.14,114.9,125.58,148.06,162.54,173.1,192.26,206.18,
            223.22,243.62,262.02,279.4,291.78,301.1,324.4,338.8,352.72,374.74,385.92,398.68,
            411.7,429.0,444.0,461.24,480.74,496.6]
blocks=[]
brush_demo=[
 'Đây là thao tác tạo và xóa vùng bảo vệ trực tiếp trên ảnh, không dùng nút đặt mask sẵn. Em nạp ảnh bốn cột, năm hàng, chọn hướng dọc và đặt cỡ cọ một pixel. Màu hồng sẽ cho biết vùng đang được bảo vệ.',
 'Em bấm Cọ vẽ, giữ chuột và kéo qua hai pixel ở cột một và cột hai của hàng hai. Khi thả chuột, vùng màu hồng được lưu vào mask. Hai pixel này đã được bảo vệ; dữ liệu màu của ảnh vẫn giữ nguyên.',
 'Em bấm Xem một seam. Quy hoạch động chạy lại với vùng vừa tô bằng cọ. Đường vàng đi qua cột không ở hàng hai và tránh cả hai pixel màu hồng. Ảnh vẫn có bốn cột, năm hàng; xem seam chưa xóa điểm ảnh.',
 'Bây giờ em bấm Tẩy và kéo trên pixel ở cột hai, hàng hai. Màu hồng tại pixel đó biến mất vì mask đã được gỡ. Pixel ở cột một vẫn được bảo vệ. Tẩy chỉ gỡ vùng bảo vệ nơi con trỏ đi qua, không xóa pixel và không sửa màu ảnh.',
 'Em bấm Xem một seam lần nữa. Pixel ở cột hai, hàng hai đã được mở lại, nên seam đi qua pixel này như đường ban đầu. Tổng chi phí trở về khoảng một nghìn hai trăm năm mươi lăm phẩy ba. Phần bảo vệ còn lại ở cột một vẫn được tôn trọng.',
 'Cuối cùng, em bấm Xóa mask để gỡ toàn bộ vùng bảo vệ còn lại. Tẩy dùng khi chỉ muốn sửa một phần vùng đã tô; Xóa mask dùng khi muốn bỏ tất cả. Trong cả hai thao tác, ảnh nguồn vẫn giữ nguyên màu và kích thước.',
]
protection=[
 ('00.png','Em mở ví dụ bảo vệ điểm ảnh để đối chiếu cùng một ảnh trước và sau khi đặt mask. Ảnh ví dụ có bốn cột, năm hàng. Trước hết, em chạy khi chưa bảo vệ. Seam từ trên xuống đi qua các cột ba, ba, hai, hai, một; tổng năng lượng khoảng một nghìn hai trăm năm mươi lăm phẩy ba. Đường này đi qua pixel ở cột hai, hàng hai.'),
 ('01.png','Bây giờ em bảo vệ đúng pixel ở cột hai, hàng hai và chạy lại. Màu nguồn của ảnh vẫn giữ nguyên, chỉ mask thay đổi. Đường seam mới đi qua các cột hai, một, không, không, một và tránh pixel đã bảo vệ. Tổng chi phí tăng lên khoảng một nghìn ba trăm linh năm phẩy hai. Đây là seam tối ưu trong những đường còn hợp lệ sau khi thêm ràng buộc.'),
 ('02.png','Trong bảng quy hoạch động, ô được bảo vệ có chi phí đê bằng vô cùng. Năng lượng riêng của pixel vẫn khoảng hai trăm linh một. Như vậy, mask không sửa màu nguồn và không làm năng lượng biến mất; nó loại pixel này khỏi đường đi. Các ô phía sau chỉ xét những tiền nhiệm có đường hợp lệ.'),
 ('03.png','Em chọn xóa seam có bảo vệ. Chiều rộng giảm từ bốn xuống ba, chiều cao vẫn là năm. Pixel được bảo vệ không bị xóa; nó chuyển từ cột hai sang cột một, vẫn ở hàng hai, vì một pixel bên trái đã bị loại. Chương trình đối chiếu dữ liệu màu và mask thật của ảnh mới với ảnh nguồn. Thông báo xác nhận cho thấy màu đỏ hai mươi ba, lục bốn mươi ba, lam hai mươi và alpha hai trăm năm mươi lăm được giữ nguyên.'),
 ('04.png','Tiếp theo, em bảo vệ cả hàng hai. Mọi seam dọc từ trên xuống dưới đều phải đi qua hàng này, nên không còn đường hợp lệ. Chương trình báo không có seam và giữ ảnh bốn nhân năm. Nó không bỏ qua vùng bảo vệ để cố thu nhỏ ảnh.'),
 ('05.png','Bảng đê cho thấy toàn bộ hàng được bảo vệ và các ô không còn đường đi phía sau đều mang giá trị vô cùng. Khi dùng ảnh riêng, người dùng có thể tô bằng cọ, xóa bằng tẩy rồi chạy lại. Tắt lớp hiển thị mask chỉ ẩn màu phủ, không gỡ bảo vệ. Các hình trong đoạn này là checkpoint thật, được giữ trên màn hình để đối chiếu từng kết quả.'),
]
for i,text in enumerate(paragraphs):
    if i==14:
        sentences=text.split('. ')
        cuts=[223.22,229.22,230.92,236.76,240.1,243.62]
        assert len(sentences)==5
        for j,sentence in enumerate(sentences):
            blocks.append({'label':f'DP write checkpoint {j+1}','text':sentence.rstrip('.')+'.',
                           'sourceStart':cuts[j],'sourceEnd':cuts[j+1]})
    elif i==19:
        sentences=text.split('. ')
        cuts=[301.1,307.78,313.86,318.26,324.4]
        assert len(sentences)==4
        for j,sentence in enumerate(sentences):
            blocks.append({'label':f'Endpoint and backtracking {j+1}','text':sentence.rstrip('.')+'.',
                           'sourceStart':cuts[j],'sourceEnd':cuts[j+1]})
    elif i==22:
        blocks.extend({'label':f'Brush and eraser {j+1}','text':text,
                       'sourceMedia':f'.work/brush_eraser_video/tool-{j+1:02}.mp4'} for j,text in enumerate(brush_demo))
    else:
        blocks.append({'label':f'Original narration paragraph {i+1}','text':text,
                       'sourceStart':boundaries[i],'sourceEnd':boundaries[i+1]})
    if i==23:
        blocks.extend({'label':f'Protection explanation {j+1}','text':text,
                       'still':f'.work/protection_video/{file}'} for j,(file,text) in enumerate(protection))
for index,block in enumerate(blocks):
    block['id']=index
    block['speechText']=block['text'].replace('DP','đi pi').replace('RGB','đỏ, lục, lam')
    block['textSha256']=hashlib.sha256(block['speechText'].encode()).hexdigest()
(WORK/'speech-plan.json').write_text(json.dumps(blocks,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'media/thuyet_minh_day_du.md').write_text('\n\n'.join(b['text'] for b in blocks)+'\n',encoding='utf-8')
if args.prepare_only:
    print('Prepared',len(blocks),'spoken blocks',flush=True)
    raise SystemExit(0)

def synthesize():
    # Downloads are a separate step. Block network connections throughout inference.
    os.environ['HF_HOME']=str(ROOT/'.work/models/vieneu-hf')
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
    def offline_only(*args,**kwargs):
        raise RuntimeError('Network is disabled while synthesizing project narration')
    socket.socket.connect=offline_only
    socket.socket.connect_ex=offline_only
    if args.engine=='vieneu':
        sys.path.insert(0,str(ROOT/'.work/runtime/vieneu'))
        from vieneu import Vieneu
        voice=Vieneu(backend='onnx',device='cpu',precision='fp32',threads=4)
        assert voice.resolve_voice_name('Hải Đăng')
    else:
        sys.path.insert(0,str(ROOT/'.work/runtime/local-tts'))
        from piper import PiperVoice,SynthesisConfig
        voice=PiperVoice.load(str(MODEL),use_cuda=False)
        config=SynthesisConfig(length_scale=1.05)
    for block in blocks:
        file=WORK/f"speech-{block['id']:02}.wav"
        meta=WORK/f"speech-{block['id']:02}.json"
        if file.exists() and meta.exists():
            previous=json.loads(meta.read_text())
            if previous.get('textSha256')==block['textSha256'] and previous.get('voice')==VOICE:continue
        # Reuse byte-identical speech from the earlier locally generated voice.
        reused=False
        for old_meta in (ROOT/'.work/full_voice_demo').glob('speech-*.json'):
            previous=json.loads(old_meta.read_text())
            if not isinstance(previous,dict) or not old_meta.with_suffix('.wav').exists():continue
            if previous.get('textSha256')==block['textSha256'] and previous.get('voice')==VOICE:
                shutil.copy2(old_meta.with_suffix('.wav'),file);shutil.copy2(old_meta,meta)
                reused=True;break
        if reused:continue
        if args.engine=='vieneu':
            voice.save(voice.infer(block['speechText'],voice='Hải Đăng'),str(file))
        else:
            with wave.open(str(file),'wb') as output:
                voice.synthesize_wav(block['speechText'],output,syn_config=config)
        with av.open(str(file)) as c:duration=c.duration/av.time_base
        assert duration>.2
        meta.write_text(json.dumps({'voice':VOICE,'textSha256':block['textSha256'],
                                   'durationSeconds':duration,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}),encoding='utf-8')
        print('Voice',block['id']+1,'/',len(blocks),round(duration,2),'seconds',flush=True)
synthesize()
if args.tts_only:raise SystemExit(0)

timeline=[]
cursor=0
for block in blocks:
    audio=WORK/f"speech-{block['id']:02}.wav"
    info=json.loads((WORK/f"speech-{block['id']:02}.json").read_text())
    # A short pause gives the viewer time to read the recorded state.
    duration=math.ceil((info['durationSeconds']+.25)*30)/30
    clip=WORK/f"clip-{block['id']:02}.mp4"
    source=ROOT/block['sourceMedia'] if 'sourceMedia' in block else SOURCE
    if 'sourceMedia' in block:
        with av.open(str(source)) as c:source_duration=c.duration/av.time_base
        block['sourceStart']=0;block['sourceEnd']=source_duration
        block['sourceMediaSha256']=hashlib.sha256(source.read_bytes()).hexdigest()
    inputs=['-i',str(source)] if 'sourceStart' in block else ['-loop','1','-i',str(ROOT/block['still'])]
    if 'sourceStart' in block:
        ratio=duration/(block['sourceEnd']-block['sourceStart'])
        vf=f"trim=start={block['sourceStart']}:end={block['sourceEnd']},setpts=(PTS-STARTPTS)*{ratio},fps=30,tpad=stop_mode=clone:stop_duration=1"
    else:vf='fps=30,scale=1600:1200'
    cmd=[FFMPEG,'-y',*inputs,'-i',str(audio),'-filter_complex',
         f'[0:v]{vf}[v];[1:a]aresample=44100,apad[a]',
         '-map','[v]','-map','[a]','-t',f'{duration:.9f}','-c:v','libx264','-preset','veryfast','-crf','18',
         '-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','44100','-ac','1','-movflags','+faststart',str(clip)]
    reused=False
    if 'sourceMedia' not in block:
        cache_manifest=ROOT/'docs/assets/full_voice_demo/validation_before_brush.json'
        if not cache_manifest.exists():cache_manifest=ROOT/'docs/assets/full_voice_demo/validation.json'
        old=json.loads(cache_manifest.read_text(encoding='utf-8'))
        for previous in old['timeline']:
            if all(previous.get(k)==block.get(k) for k in ['textSha256','sourceStart','sourceEnd','still']) and previous['voice']==VOICE:
                cached=ROOT/f".work/full_voice_demo/clip-{previous['id']:02}.mp4"
                if cached.exists():shutil.copy2(cached,clip);reused=True;break
    if not reused:
        with (WORK/f"clip-{block['id']:02}.log").open('wb') as log:
            subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=log)
    timeline.append({**block,'start':round(cursor,6),'duration':duration,'voice':VOICE,
                     'speechDuration':info['durationSeconds'],'speechSha256':info['sha256']})
    cursor+=duration
    print('Rendered',block['id']+1,'/',len(blocks),flush=True)
concat=WORK/'clips.txt'
concat.write_text('\n'.join(f"file 'clip-{b['id']:02}.mp4'" for b in blocks),encoding='utf-8')
render=WORK/'video_demo_full_voice.render.mp4'
with (WORK/'concat.log').open('wb') as log:
    subprocess.run([FFMPEG,'-y','-f','concat','-safe','0','-i',str(concat),'-c:v','copy',
                    '-af','aresample=async=1:first_pts=0','-c:a','aac','-b:a','192k',
                    '-movflags','+faststart',str(render)],
                   check=True,stdout=subprocess.DEVNULL,stderr=log)
audio_render=WORK/'voice_demo_full.mp3'
subprocess.run([FFMPEG,'-y','-i',str(render),'-vn','-c:a','libmp3lame','-b:a','192k',str(audio_render)],
               check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with av.open(str(render)) as c:duration=c.duration/av.time_base
with av.open(str(render)) as c:frames=sum(1 for _ in c.decode(video=0))
with av.open(str(render)) as c:audio_samples=sum(f.samples for f in c.decode(audio=0))
assert abs(duration-cursor)<1,(duration,cursor)
assert frames==round(cursor*30),(frames,cursor)
for label in ['DP write checkpoint 1','DP write checkpoint 3','Endpoint and backtracking 2',
              'Brush and eraser 1','Brush and eraser 2','Brush and eraser 3',
              'Brush and eraser 4','Brush and eraser 5','Brush and eraser 6',
              'Protection explanation 1','Protection explanation 2','Protection explanation 3',
              'Protection explanation 4','Protection explanation 5','Protection explanation 6']:
    entry=next(t for t in timeline if t['label']==label)
    when=entry['start']+min(2,entry['duration']/2)
    with av.open(str(render)) as c:
        c.seek(int(when*av.time_base))
        frame=next(f for f in c.decode(video=0) if float(f.time)>=when)
        frame.to_image().save(WORK/f"review-{entry['id']:02}.png")
validation={'status':'PENDING_VISUAL_AND_SPEECH_REVIEW','date':'2026-10-14','voice':VOICE,
            'voiceType':'Standard synthetic Vietnamese voice; not voice cloning',
            'synthesisLocation':'Local CPU ONNX inference; narration was not sent to any TTS service',
            'networkConnectionsBlockedDuringSynthesis':True,
            'voiceModelFiles':json.loads((ROOT/'.work/models/vieneu-hf/model-files.json').read_text()) if args.engine=='vieneu' else [{'sha256':hashlib.sha256(MODEL.read_bytes()).hexdigest()}],
            'voiceModelSource':'https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo' if args.engine=='vieneu' else 'https://huggingface.co/rhasspy/piper-voices/tree/main/vi/vi_VN/vais1000/medium',
            'sourceNarration':'media/thuyet_minh_day_du.md','sourceAudio':'media/voice_demo_full.mp3',
            'durationSeconds':duration,'frames':frames,'decodedAudioSamples':audio_samples,
            'fullVideoDecode':'PASS','fullAudioDecode':'PASS','speechBlocks':len(timeline),
            'everyBlockNarrated':True,'originalFootage':str(SOURCE.relative_to(ROOT)).replace('\\','/'),
            'protectionFootage':'Captioned screenshots of observed real UI checkpoints',
            'brushEraserFootage':'Recorded live pointer interactions with brush, eraser and clear mask; no preset mask assignment',
            'timeline':timeline,'videoSha256':hashlib.sha256(render.read_bytes()).hexdigest(),
            'audioSha256':hashlib.sha256(audio_render.read_bytes()).hexdigest()}
assets=ROOT/'docs/assets/full_voice_demo'
assets.mkdir(parents=True,exist_ok=True)
(assets/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
previous=WORK/'video_demo_before_full_voice.mp4'
if not previous.exists():shutil.copy2(ROOT/'media/video_demo.mp4',previous)
shutil.copy2(render,ROOT/'media/video_demo.mp4')
shutil.copy2(audio_render,ROOT/'media/voice_demo_full.mp3')
print(json.dumps({'video':'media/video_demo.mp4','duration':duration,'voice':VOICE,'blocks':len(timeline)},ensure_ascii=False),flush=True)
