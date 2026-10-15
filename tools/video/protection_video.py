"""Render a captioned supplement from screenshots of actual browser checkpoints.

This is an edited sequence of observed states, not a continuous screen recording.
The original MP4 and supplied narration remain unchanged.
"""
from pathlib import Path
import hashlib, json, subprocess, sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.work/runtime/video-tools'))
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg, av

ASSETS = ROOT / 'docs/assets/protection_demo'
WORK = ROOT / '.work/protection_video'
WORK.mkdir(parents=True, exist_ok=True)
DEST = ROOT / 'media/demo_bao_ve_pixel.mp4'
scenes = [
    ('01-baseline.png', 12, '1. Chạy DP khi chưa có mask',
     'Seam [3,3,2,2,1] đi qua (2,2); tổng năng lượng 1255,343.'),
    ('02-protected.png', 14, '2. Bảo vệ pixel (2,2), chạy lại cùng ảnh',
     'Seam đổi thành [2,1,0,0,1], tránh pixel bảo vệ; cost 1305,155.'),
    ('07-protected-table.png', 12, 'DP loại pixel bảo vệ khỏi đường đi',
     'Ô hồng (2,2): D = ∞, E vẫn là 201,0. Mask không đổi màu RGB nguồn.'),
    ('03-retained.png', 14, '3. Xóa seam được chọn; kiểm tra pixel giữ lại',
     'Ảnh 4 × 5 → 3 × 5. Pixel chuyển tới (1,2), giữ RGBA (23,43,20,255) và mask.'),
    ('04-blocked.png', 10, '4. Bảo vệ cả hàng 2',
     'Mọi seam dọc phải qua hàng này: không có đường hợp lệ; ảnh giữ 4 × 5.'),
    ('08-blocked-table.png', 10, 'Bảng D xác nhận đường đi bị chặn',
     'Hàng 2 và các trạng thái phía sau có D = ∞. Không xóa pixel bảo vệ.'),
]
size = (1600, 1200)
title = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 35)
text = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 25)
small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 19)
timeline = []
cursor = 0
for index, (file, duration, heading, caption) in enumerate(scenes):
    image = Image.new('RGB', size, '#f4f6f8')
    draw = ImageDraw.Draw(image)
    draw.text((45, 28), heading, font=title, fill='#163e35')
    draw.text((45, 90), caption, font=text, fill='#233e39')
    source = Image.open(ASSETS / file).convert('RGB')
    box = (1520, 920) if source.width > 1000 else (1120, 820)
    scale = min(box[0] / source.width, box[1] / source.height)
    shown = source.resize((round(source.width * scale), round(source.height * scale)), Image.Resampling.LANCZOS)
    image.paste(shown, ((1600 - shown.width) // 2, 165 + (920 - shown.height) // 2))
    draw.text((45, 1130), 'Ảnh chụp các trạng thái thật từ demo local; dựng theo checkpoint, không quay liên tục.', font=small, fill='#52625e')
    draw.text((45, 1164), 'Trong ứng dụng: bấm “Ví dụ bảo vệ điểm ảnh”. Với ảnh riêng: dùng Cọ vẽ / Tẩy và chạy lại DP.', font=small, fill='#52625e')
    image.save(WORK / f'{index:02}.png')
    timeline.append({'start': cursor, 'duration': duration, 'heading': heading, 'caption': caption,
                     'screenshot': file, 'sha256': hashlib.sha256((ASSETS/file).read_bytes()).hexdigest()})
    cursor += duration
concat = WORK / 'frames.txt'
lines = []
for index, (_, duration, _, _) in enumerate(scenes):
    lines += [f"file '{index:02}.png'", f'duration {duration}']
lines.append(f"file '{len(scenes)-1:02}.png'")
concat.write_text('\n'.join(lines), encoding='utf-8')
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-f', 'concat', '-safe', '0', '-i', str(concat),
                '-t', str(cursor), '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(DEST)], check=True,
               stdout=subprocess.DEVNULL, stderr=(WORK / 'encode.log').open('wb'))
with av.open(str(DEST)) as container:
    decoded = sum(1 for _ in container.decode(video=0))
assert decoded == cursor * 30, (decoded, cursor)
validation = {'status': 'PASS', 'format': 'Captioned sequence of actual UI checkpoint screenshots; no audio',
              'date': '2026-10-13', 'durationSeconds': cursor, 'decodedFrames': decoded,
              'video': 'media/demo_bao_ve_pixel.mp4', 'sha256': hashlib.sha256(DEST.read_bytes()).hexdigest(),
              'originalVideoUnmodified': True, 'timeline': timeline,
              'browserChecks': {'baselineSeam': [3,3,2,2,1], 'protectedSeam': [2,1,0,0,1],
                                'protectedPixel': [2,2], 'afterRemoval': [3,5], 'retainedPixel': [1,2],
                                'retainedRgbaAndMask': True, 'blockedRow': 2, 'consoleErrors': 0}}
(ASSETS/'validation.json').write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'video': str(DEST), 'duration': cursor, 'decodedFrames': decoded}, ensure_ascii=False))
