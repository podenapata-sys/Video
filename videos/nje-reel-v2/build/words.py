import json,subprocess,numpy as np
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../assets/raw/vo.mp3','-f','s16le','-ar','16000','-ac','1','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m=WhisperModel("large-v3",device="cpu",compute_type="int8")
segs,_=m.transcribe(a,language="en",word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False)
W=[]
for s in segs:
    for w in s.words: W.append({"w":w.word.strip(),"s":round(w.start,3),"e":round(w.end,3)})
json.dump(W,open("words.json","w"),indent=1); print(" ".join(f"{x['w']}@{x['s']}" for x in W))
