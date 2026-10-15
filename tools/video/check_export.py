from capture import *
from PIL import Image

b=Capture();b.call('Browser.setDownloadBehavior',{'behavior':'allow','downloadPath':str(OUT/'downloads'),'eventsEnabled':True})
b.scroll('.input-tools');b.click_selector('.input-tools summary')
# Replay the saved final result as input for an isolated export check after
# recording; the main recording already contains the real 128-seam run.
b.upload(ROOT/'docs/assets/real_image_demo/test_01-export.png')
b.wait('window.__videoInput.width===512&&window.__videoInput.height===426&&window.__videoBatch.dpDone===0')
b.js(r'''(()=>{window.__videoExportData=null;const create=URL.createObjectURL;URL.createObjectURL=function(blob){if(blob.type==='image/png')blob.arrayBuffer().then(buf=>{let s='';for(const v of new Uint8Array(buf))s+=String.fromCharCode(v);window.__videoExportData=btoa(s)});return create.call(this,blob)}})()''')
b.click('Tải PNG');b.wait('!!window.__videoExportData')
raw=base64.b64decode(b.js('window.__videoExportData'))
(OUT/'downloads/seam-carving.png').write_bytes(raw)
actual=Image.open(OUT/'downloads/seam-carving.png').convert('RGBA')
reference=Image.open(ROOT/'docs/assets/real_image_demo/test_01-export.png').convert('RGBA')
assert actual.size==(512,426) and actual.tobytes()==reference.tobytes()
(OUT/'export-check.json').write_text(json.dumps({'status':'PASS','dimensions':[512,426],
    'method':'PNG Blob produced by actual Tải PNG click; isolated export check after replaying the previously verified final result as input',
    'matchesPreviouslyVerifiedFinalResult':True},ensure_ascii=False,indent=2),encoding='utf-8')
b.alive=False;b.ws.close();print('EXPORT PASS',actual.size,flush=True)
