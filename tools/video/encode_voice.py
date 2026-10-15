from pathlib import Path
import sys, json, bisect, subprocess, math, hashlib
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'.work/voice_video'
sys.path.insert(0,str(ROOT/'.work/runtime/video-tools'))
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg, av, numpy as np

source=ROOT/'media/voice_demo.mp3'; dest=OUT/'video_demo.render.mp4'; final_dest=ROOT/'media/video_demo.mp4'
transcript=json.loads((OUT/'transcript.json').read_text(encoding='utf-8'))
assert hashlib.sha256(source.read_bytes()).hexdigest()==transcript['sourceSha256']
duration=transcript['duration']; fps=30; size=(1600,1200)
frames=json.loads((OUT/'frames.json').read_text()); stamps=[f['t'] for f in frames]
actions=json.loads((OUT/'actions.json').read_text(encoding='utf-8'))
for a in actions:
    if a['label'].startswith('Backtrack '):
        i=int(a['label'].split()[-1])
        if i>0:a['cue']=311.78+(i-1)*.35;a['duration']=.24
    if a['label'] in ['Right boundary has two predecessors','Toggle mask display','Toggle seam display']:
        # Omit setup from these short inserts; display the real resulting state.
        a['rawStart']=max(a['rawStart'],a['rawEnd']-.35)
actions.sort(key=lambda a:a['cue']);cues=[a['cue'] for a in actions]
wide=(0,0,1600,1200);detail=(716,380,1560,1013);bottom=(716,480,1560,1113)
def focus_rect(a):
    if a['label']=='Completed table and minimum endpoint' or a['label'].startswith('Backtrack'):return bottom
    if a.get('focus')=='detail':return detail
    return wide
def moment(t):
    i=max(0,bisect.bisect_right(cues,t)-1);a=actions[i]
    progress=min(1,max(0,(t-a['cue'])/a['duration']))
    raw=a['rawStart']+(a['rawEnd']-a['rawStart'])*progress
    if a['label']=='Target 512 and pause' and t<a['cue']+a['duration']:
        # Keep target entry, click, and pause aligned with their spoken words;
        # compress only the waiting interval between starting and pausing.
        z=a['rawEnd']-a['rawStart']
        anchors=[(411.70,0),(412.44,min(.85,z)),(413.78,min(1.25,z)),(415.05,min(2.1,z)),(416.02,max(2.1,z-.9)),(416.4,z)]
        raw=a['rawStart']+float(np.interp(t,[x for x,y in anchors],[y for x,y in anchors]))
    current=focus_rect(a);previous=focus_rect(actions[max(0,i-1)])
    zoom=min(1,max(0,(t-a['cue'])/.55));zoom=zoom*zoom*(3-2*zoom)
    rect=tuple(round(x+(y-x)*zoom) for x,y in zip(previous,current))
    return raw,rect,a

font_path=Path('C:/Windows/Fonts/arial.ttf');font_bold=Path('C:/Windows/Fonts/arialbd.ttf')
font=ImageFont.truetype(str(font_path),22);bold=ImageFont.truetype(str(font_bold),26)
comparison_path=ROOT/'docs/assets/real_image_demo/test_01-comparison-ui.png'
comparison_source=Image.open(comparison_path).convert('RGB')
# This is a verified capture of the same application's comparison section,
# with the same input and byte-identical 128-seam output. Reuse the capture
# as an editorial cutaway; do not pretend the missed recording click worked.
comparison=Image.new('RGB',size,'#f4f5f7')
cd=ImageDraw.Draw(comparison)
cd.text((72,115),'Đối chiếu kết quả trên cùng một ảnh',font=ImageFont.truetype(str(font_bold),38),fill='#143c38')
cd.text((72,180),'Ảnh gốc: 640 × 426  •  Đầu ra: 512 × 426',font=bold,fill='#50676b')
region=(165,4510,1715,4950)
panel=comparison_source.crop(region).resize((1600,round(440*1600/1550)),Image.Resampling.LANCZOS)
comparison.paste(panel,(0,330))
cd.text((72,960),'128 seam dọc đã được xóa; chiều cao giữ nguyên.',font=bold,fill='#143c38')
pair_right=(800,280,1600,880);pair_left=(0,280,800,880)
comparison_camera=[(443.9,wide),(447.1,pair_right),(452.0,pair_left),(457.45,wide)]
def comparison_view(t):
    i=max(0,bisect.bisect_right([x[0] for x in comparison_camera],t)-1)
    cue,current=comparison_camera[i];previous=comparison_camera[max(0,i-1)][1]
    z=min(1,max(0,(t-cue)/.65));z=z*z*(3-2*z)
    rect=tuple(round(x+(y-x)*z) for x,y in zip(previous,current))
    return comparison if rect==wide else comparison.crop(rect).resize(size,Image.Resampling.LANCZOS)
def callout(t,a):
    if t<7:return 'TRỰC QUAN QUY HOẠCH ĐỘNG TRONG SEAM CARVING'
    if t<45.2:return 'Giới thiệu giao diện • ảnh mẫu của ứng dụng'
    if 96.1<=t<125.5:return 'E đã chuẩn bị từ RGB • D chưa được tính'
    if 223.2<=t<230.9:return 'Ghi D = 697,3 • parent chưa ghi'
    if 230.9<=t<236.7:return 'Bước kế tiếp: lưu parent = (3, 1)'
    if 319.1<=t<321.2:return 'Seam: bật/tắt đường hiển thị • ảnh giữ nguyên kích thước'
    if 313.8<=t<324.3:return 'Seam dọc: [3, 3, 2, 2, 1] • tổng năng lượng 1255,3'
    if 164.5<=t<166.3:return 'Biên phải: chỉ xét hai tiền nhiệm hợp lệ'
    if 364.4<=t<367.7:return 'Mask: bật/tắt lớp hiển thị • vùng bảo vệ vẫn giữ nguyên'
    if 383.3<=t<385.8:return 'Zoom chỉ đổi tỷ lệ hiển thị, không đổi dữ liệu ảnh'
    if 416.5<=t<426.9:
        factor=(a['rawEnd']-a['rawStart'])/a['duration']
        return f'Đoạn xử lý được tua nhanh ×{factor:.1f} • giữ nguyên giọng thuyết minh'
    if 427.2<=t<431.3:return 'Ví dụ riêng: Hủy tác vụ và giữ ảnh đã xử lý'
    if 435.8<=t<443.8:return 'Lịch sử: 127 lượt của tác vụ • tổng cộng 128 seam đã xóa'
    if 461.2<=t<478.5:return 'QA ngày 06/10: 26 dataset • 97 kiểm tra dữ liệu • 37 unit test • 33 ca UI đạt'
    if 478.5<=t<491.8:return 'DP tối ưu một seam hiện tại • quan sát ảnh thật chưa phải đánh giá chất lượng chung'
    if t>=492.2:return 'EM CẢM ƠN CÔ ĐÃ LẮNG NGHE'
    return None
def overlay(im,text,t):
    if not text:return im
    rgba=im.convert('RGBA');layer=Image.new('RGBA',size,(0,0,0,0));d=ImageDraw.Draw(layer)
    f=bold if t<7 or t>=492.2 else font
    w=d.textbbox((0,0),text,font=f)[2];x=(size[0]-w)/2
    y=size[1]-62;d.rounded_rectangle((max(10,x-22),y-12,min(size[0]-10,x+w+22),size[1]-10),radius=10,fill=(14,36,32,235))
    d.text((x,y),text,font=f,fill=(255,255,255,255))
    return Image.alpha_composite(rgba,layer).convert('RGB')

cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x1200','-r',str(fps),'-i','pipe:0',
    '-i',str(source),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-ar','44100','-t',str(duration),'-movflags','+faststart',str(dest)]
with (OUT/'ffmpeg.log').open('wb') as err:
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=err);cached_i=-1;cached_key=None;rawbytes=None
    for n in range(math.ceil(duration*fps)):
        t=n/fps;rawtime,rect,a=moment(t);i=max(0,bisect.bisect_right(stamps,rawtime)-1);label=callout(t,a);key=(i,rect,label)
        if t>=443.9:
            # Keep these comparisons visible through the spoken evaluation and
            # conclusion, instead of the unusable captured history-table tail.
            view=overlay(comparison_view(t),label,t)
            p.stdin.write(view.tobytes())
            if n%(fps*15)==0:print('Encoded',int(t),'/',round(duration,1),'seconds',flush=True)
            continue
        if i!=cached_i:
            im=Image.open(OUT/frames[i]['file']).convert('RGB')
            if im.size!=size:
                assert 1500<=im.width<=1600 and im.height<=1200,im.size
                # Chrome sometimes clips blank space below short documents.
                # Pad that space, preserving the UI's pixel scale and position.
                padded=Image.new('RGB',size,'#f4f5f7');padded.paste(im,(0,0));im=padded
            cached_i=i
        if key!=cached_key:
            view=im if rect==wide else im.crop(rect).resize(size,Image.Resampling.LANCZOS)
            view=overlay(view,label,t);rawbytes=view.tobytes();cached_key=key
        p.stdin.write(rawbytes)
        if n%(fps*15)==0:print('Encoded',int(t),'/',round(duration,1),'seconds',flush=True)
    p.stdin.close();rc=p.wait()
    if rc:raise RuntimeError((OUT/'ffmpeg.log').read_text(errors='replace')[-4000:])
with av.open(str(dest)) as c:
    v=c.streams.video[0];a=c.streams.audio[0]
    validation={'sourceAudio':'media/voice_demo.mp3','sourceAudioSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'durationSeconds':c.duration/av.time_base,'video':{'codec':v.codec_context.name,'width':v.width,'height':v.height,'fps':str(v.average_rate),'frames':v.frames},
        'audio':{'codec':a.codec_context.name,'sampleRate':a.rate,'channels':a.codec_context.channels},'sizeBytes':dest.stat().st_size,
        'captureFrames':len(frames),'uiCues':len(actions),'processingAcceleration':next((x['rawEnd']-x['rawStart'])/x['duration'] for x in actions if x['label'].startswith('Resume -')),
        'separateCancelExampleLabeled':True,'sourceAudioUnmodified':True,'applicationSourceModified':False,
        'comparisonCutaway':{'source':'docs/assets/real_image_demo/test_01-comparison-ui.png',
            'sourceSha256':hashlib.sha256(comparison_path.read_bytes()).hexdigest(),'fromSeconds':443.9,
            'method':'Cropped actual prior UI capture, with editorial camera zoom and verified size labels.',
            'sameInputAndOutputAsRecordedDemo':True,'missedComparisonClickReplaced':True,'sourceCrop':list(region)}}
(OUT/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
dest.replace(final_dest)
print('MP4 READY',final_dest,json.dumps(validation),flush=True)
