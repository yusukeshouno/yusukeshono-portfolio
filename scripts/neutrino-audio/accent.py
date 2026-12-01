"""Measure the pitch accent of ニュートリノ in an mp3 (praat-parselmouth + whisper word timestamps).
Expected Tokyo accent: ニュ low/high, ー high, トリノ falls."""
import sys,json,uuid,urllib.request,subprocess,tempfile,os
import numpy as np,parselmouth
def words(path):
    b=uuid.uuid4().hex;parts=[f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k,v in [("model","whisper-1"),("language","ja"),("response_format","verbose_json"),("timestamp_granularities[]","word")]]
    parts+=[f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode(),open(path,'rb').read(),f'\r\n--{b}--\r\n'.encode()]
    r=urllib.request.Request('https://api.openai.com/v1/audio/transcriptions',data=b''.join(parts),headers={'Authorization':'Bearer '+os.environ.get('OPENAI_API_KEY',''),'Content-Type':f'multipart/form-data; boundary={b}'})
    return json.load(urllib.request.urlopen(r,timeout=120))['words']
def analyse(path):
    wav=tempfile.mktemp(suffix='.wav');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',path,'-ac','1','-ar','24000',wav],check=True)
    snd=parselmouth.Sound(wav);pit=snd.to_pitch(time_step=0.01,pitch_floor=120,pitch_ceiling=500);t=pit.xs();f=pit.selected_array['frequency']
    ws=words(path);out=[]
    # find spans covering ニュートリノ (may be split over several word tokens)
    txt='';spans=[]
    for w in ws:
        for ch in w['word']: spans.append((ch,w['start'],w['end']))
    s=''.join(c for c,_,_ in spans);i=0
    for key in ('ニュートリノ','ミュートリノ'):
        j=s.find(key)
        while j>=0:
            a=spans[j][1];e=spans[j+len(key)-1][2]
            if e-a<0.25: e=a+0.6
            seg=[(tt,ff) for tt,ff in zip(t,f) if a<=tt<=e and ff>0]
            if len(seg)>5:
                ts=np.array([x[0] for x in seg]);fs=np.array([x[1] for x in seg]);u=(ts-a)/(e-a)
                st=lambda lo,hi:float(np.median(fs[(u>=lo)&(u<hi)])) if ((u>=lo)&(u<hi)).sum() else float('nan')
                ny,nb,tr=st(0,.22),st(.22,.45),st(.55,1.01)
                if any(v!=v for v in (ny,nb,tr)): j=s.find(key,j+1);continue
                semi=lambda x,y:12*np.log2(y/x)
                ok=semi(ny,nb)>0.5 and semi(nb,tr)<-1.5
                out.append(dict(nyu=round(ny),bar=round(nb),torino=round(tr),rise=round(semi(ny,nb),1),fall=round(semi(nb,tr),1),ok=bool(ok)))
            j=s.find(key,j+1)
    os.remove(wav);return out
if __name__=='__main__':
    for p in sys.argv[1:]: print(os.path.basename(p),analyse(p))
