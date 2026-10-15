"""Insert the verified mask demonstration into the main MP4, preserving its source.

The 72-second insert has on-screen captions and silence; the existing narration
before and after it is retained in order. No continuous recording is claimed.
"""
from pathlib import Path
import hashlib, json, shutil, subprocess, sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'.work/runtime/video-tools'))
import imageio_ffmpeg, av

WORK=ROOT/'.work/protection_video'
WORK.mkdir(parents=True,exist_ok=True)
SOURCE=WORK/'video_demo_before_protection.mp4'
MAIN=ROOT/'media/video_demo.mp4'
SUPPLEMENT=ROOT/'media/demo_bao_ve_pixel.mp4'
ASSETS=ROOT/'docs/assets/video_demo'
BASE_CHECKS=WORK/'main_before_protection_validation.json'
BASE_TIMELINE=WORK/'main_before_protection_timeline.json'
if not SOURCE.exists():
    shutil.copy2(MAIN,SOURCE)
    shutil.copy2(ASSETS/'validation.json',BASE_CHECKS)
    shutil.copy2(ASSETS/'timeline.json',BASE_TIMELINE)
base=json.loads(BASE_CHECKS.read_text(encoding='utf-8'))
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==base['videoSha256']
insert=386
length=72
original_duration=496.6
total=original_duration+length
filters=(
    f'[0:v]split=2[v0][v1];[v0]trim=end={insert},setpts=PTS-STARTPTS[beforev];'
    f'[v1]trim=start={insert},setpts=PTS-STARTPTS[afterv];'
    f'[0:a]asplit=2[a0][a1];[a0]atrim=end={insert},asetpts=PTS-STARTPTS[beforea];'
    f'[a1]atrim=start={insert},asetpts=PTS-STARTPTS[aftera];'
    '[1:v]setpts=PTS-STARTPTS[maskv];'
    f'anullsrc=r=44100:cl=mono,atrim=duration={length},asetpts=PTS-STARTPTS[maska];'
    '[beforev][beforea][maskv][maska][afterv][aftera]concat=n=3:v=1:a=1[v][a]'
)
render=WORK/'video_demo_with_protection.render.mp4'
with (WORK/'integrate.log').open('wb') as log:
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-i',str(SOURCE),'-i',str(SUPPLEMENT),
                    '-filter_complex',filters,'-map','[v]','-map','[a]',
                    '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30',
                    '-c:a','aac','-b:a','192k','-ar','44100','-t',str(total),
                    '-movflags','+faststart',str(render)],stdout=subprocess.DEVNULL,stderr=log,check=True)
with av.open(str(render)) as c:
    video=c.streams.video[0]
    duration=c.duration/av.time_base
    metadata={'codec':video.codec_context.name,'width':video.width,'height':video.height,
              'fps':str(video.average_rate),'frames':video.frames}
assert abs(duration-total)<.1,(duration,total)
# Decode the complete video and audio, not just their headers.
with av.open(str(render)) as c: decoded=sum(1 for _ in c.decode(video=0))
with av.open(str(render)) as c: audio_samples=sum(frame.samples for frame in c.decode(audio=0))
assert decoded==round(total*30),(decoded,total)
review_times=[385,390,401,418,432,449,457,459,567]
for t in review_times:
    with av.open(str(render)) as c:
        c.seek(int(t*av.time_base))
        frame=next(f for f in c.decode(video=0) if float(f.time)>=t)
        frame.to_image().save(WORK/f'main-review-{t}.png')
timeline=json.loads(BASE_TIMELINE.read_text(encoding='utf-8'))
for event in timeline:
    if event['seconds']>=insert:event['seconds']+=length
supplement=json.loads((ROOT/'docs/assets/protection_demo/validation.json').read_text(encoding='utf-8'))
for scene in supplement['timeline']:
    timeline.append({'seconds':insert+scene['start'],'label':'Protection insert: '+scene['heading'],
                     'source':'docs/assets/protection_demo/'+scene['screenshot'],
                     'duration':scene['duration'],'format':'Captioned actual UI checkpoint screenshot'})
current=dict(base)
current.update({'date':'2026-10-13','durationSeconds':duration,'video':metadata,
                'sizeBytes':render.stat().st_size,'videoSha256':hashlib.sha256(render.read_bytes()).hexdigest(),
                'fullVideoDecode':'PASS','fullAudioDecode':'PASS','decodedFrames':decoded,
                'decodedAudioSamples':audio_samples,'originalAudioDurationSeconds':496.58775,
                'sourceAudioUnmodified':True,
                'audioCorrelationWithSource':None,
                'audioCorrelationNote':'Historical correlation applies to the original MP4; current video inserts 72 seconds of silence. No new correlation claimed.',
                'originalVideoSha256':base['videoSha256'],
                'originalVideoStoredLocally':'.work/protection_video/video_demo_before_protection.mp4',
                'protectionInsert':{'startSeconds':insert,'endSeconds':insert+length,'durationSeconds':length,
                    'video':'media/demo_bao_ve_pixel.mp4','sha256':supplement['sha256'],
                    'format':supplement['format'],'browserChecks':supplement['browserChecks']},
                'visualReviewStatus':'PENDING','reviewImagesSeconds':review_times,
                'applicationSourceHashesMatchQASnapshot':False,
                'sourceSnapshotNote':'App protection example added on 13/10. Historical QA results retained separately.'})
current['comparisonCutaway']=dict(base['comparisonCutaway'])
current['comparisonCutaway']['fromSeconds']+=length
current['inspectionNotes']=base['inspectionNotes']+[
    'The original MP4 is archived locally; its narration continues in order after the captioned insert.',
    'At 06:26–07:38 the main video itself includes the protection example: before/after mask, D=Infinity, retained pixel after deletion, and blocked row.',
    'The insert uses actual browser checkpoint screenshots, not a continuous screen recording.']
(ASSETS/'timeline.json').write_text(json.dumps(sorted(timeline,key=lambda e:e['seconds']),ensure_ascii=False,indent=2),encoding='utf-8')
(ASSETS/'validation.json').write_text(json.dumps(current,ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copy2(render,MAIN)
print(json.dumps({'video':str(MAIN),'durationSeconds':duration,'insert':[insert,insert+length],
                  'decodedFrames':decoded,'audioSamples':audio_samples},ensure_ascii=False),flush=True)
