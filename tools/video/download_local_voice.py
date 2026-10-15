"""Download public VieNeu model files only; never reads project narration."""
from pathlib import Path
import sys,os,json,hashlib
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'.work/runtime/vieneu'))
os.environ['HF_HOME']=str(ROOT/'.work/models/vieneu-hf')
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
os.environ['HF_HUB_DISABLE_XET']='1'
from huggingface_hub import hf_hub_download
files=[]
groups=[('pnnbao-ump/VieNeu-TTS-v3-Turbo','onnx_update',[
    'vieneu_prefill.onnx','vieneu_decode_step.onnx','vieneu_acoustic_cached.onnx',
    'vieneu_backbone_shared.data','vieneu_v3_heads.npz','config.json','tokenizer.json']),
    ('OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX',None,[
    'moss_audio_tokenizer_decode_full.onnx','moss_audio_tokenizer_decode_shared.data',
    'moss_audio_tokenizer_decode_step.onnx','codec_browser_onnx_meta.json',
    'moss_audio_tokenizer_encode.onnx','moss_audio_tokenizer_encode.data'])]
for repo,subfolder,names in groups:
    for name in names:
        file=Path(hf_hub_download(repo,name,subfolder=subfolder))
        files.append({'repo':repo,'file':name,'bytes':file.stat().st_size,
                      'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
        print('Downloaded',name,file.stat().st_size,flush=True)
from vieneu import Vieneu
tts=Vieneu(backend='onnx',device='cpu',precision='fp32',threads=4)
print('Ready preset voices:',tts.list_preset_voices(),flush=True)
(ROOT/'.work/models/vieneu-hf/model-files.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
