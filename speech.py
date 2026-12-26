import ctypes as c,espeakng_loader as e,wave,json
lib=e.load_library()
rate=lib.espeak_Initialize(2,0,e.get_data_path().encode(),0)
assert rate>0 and lib.espeak_SetVoiceByName(b'vi')==0
buf=bytearray()
@c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_int,c.c_void_p)
def collect(p,n,events):
 if p:buf.extend(c.string_at(p,n*2))
 return 0
lib.espeak_SetSynthCallback(collect)
lines=['Ánh sáng mở ra không gian','Một vòng tròn màu cam xuất hiện','Ở giữa là một khối xanh','Từng góc cạnh dần thay đổi','Hai sắc màu cùng chuyển động','Vòng quay trở về điểm đầu']
words=[]
for i,line in enumerate(lines):
 buf.extend(bytes(i*10*rate-len(buf)))
 for w in line.split():
  start=len(buf)/(2*rate);s=w.encode()
  assert lib.espeak_Synth(s,len(s)+1,0,1,0,1,None,None)==0
  assert len(buf)>start*rate*2
  words.append([start,len(buf)/(2*rate),w,i])
 print(len(buf)/(2*rate))
with wave.open('voice.wav','wb') as f:
 f.setparams((1,2,rate,0,'NONE','NONE'));f.writeframes(buf)
json.dump(words,open('words.json','w'))
def stamp(t):
 n=round(t*100)
 return f'0:00:{n//100:02}.{n%100:02}'
with open('words.ass','w') as f:
 print("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,DejaVu Sans,65,&HFFFFFF,&HFFFFFF,&H140A04,&H000000,1,0,0,0,100,100,0,0,1,2,0,2,40,40,95,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text""",file=f)
 for i,line in enumerate(lines):
  group=[x for x in words if x[3]==i]
  for j,(a,b,w,_) in enumerate(group):
   txt=' '.join(r'{\c&HDEFF72&}'+v+r'{\r}' if k==j else v for k,v in enumerate(line.split()))
   print(f'Dialogue: 0,{stamp(a)},{stamp(b)},Main,,0,0,0,,{txt}',file=f)
  print(f'Dialogue: 0,{stamp(b)},{stamp(i*5+4.5)},Main,,0,0,0,,{line}',file=f)
