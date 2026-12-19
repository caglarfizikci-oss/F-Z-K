import sys, os, math, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'.')
from script import SEG
W,H,FPS=1920,1080,30
Q=Image.open("soru.png").convert("RGB")
# soru kökündeki boşluk sorununu düzelt (temiz kök yaz)
d=ImageDraw.Draw(Q); d.rectangle((0,112,1076,205),fill="white")
fq=ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",35)
d.text((22,118),"Homojen bir ortamda oluşturulan bir dalganın uzanım-konum",font=fq,fill=(35,31,32))
d.text((22,162),"ve uzanım-zaman grafikleri aşağıda gösterilmiştir.",font=fq,fill=(35,31,32))
S=1040/Q.height; QW=int(Q.width*S); QX,QY=40,20
Qs=Q.resize((QW,1040),Image.LANCZOS)
def P(x,y): return (QX+x*S, QY+y*S)
HAND=ImageFont.truetype("caveat.ttf",64); HAND_S=ImageFont.truetype("caveat.ttf",52)
GREEK=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",50)
GREEK_S=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",40)
RED=(220,40,40); BLUE=(25,70,170)
PX0=QX+QW+60; PANEL=(PX0-20,40,W-40,H-40)

def tts(i,text):
    f=f"seg{i}.wav"; mp=f"seg{i}.mp3"
    env=dict(os.environ, SSL_CERT_FILE="/root/.ccr/ca-bundle.crt")
    subprocess.run(["edge-tts","--proxy",os.environ["HTTPS_PROXY"],"--voice","tr-TR-EmelNeural","--rate=-6%","--text",text,"--write-media",mp],check=True,env=env)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",mp,"-ar","22050","-ac","1",f],check=True)
    with wave.open(f) as w: return f, w.getnframes()/w.getframerate()

def text_img(s, font, gfont, color):
    # λ için yedek yazı tipi
    parts=[]; x=0
    for ch in s:
        f=gfont if ch=="λ" else font
        parts.append((ch,f,x)); x+=f.getlength(ch)
    h=int(font.size*1.4); im=Image.new("RGBA",(int(x)+10,h),(0,0,0,0)); dd=ImageDraw.Draw(im)
    for ch,f,xx in parts:
        dd.text((xx, h*0.72), ch, font=f, fill=color, anchor="ls")
    return im

def pen(draw,x,y):
    # basit kalem: ucu (x,y)
    a=math.radians(-55); L=110; w=14
    ux,uy=math.cos(a),math.sin(a); nx,ny=-uy,ux
    tip=(x,y); b1=(x+ux*22+nx*w/2,y+uy*22+ny*w/2); b2=(x+ux*22-nx*w/2,y+uy*22-ny*w/2)
    e1=(b1[0]+ux*L,b1[1]+uy*L); e2=(b2[0]+ux*L,b2[1]+uy*L)
    draw.polygon([b1,e1,e2,b2],fill=(60,60,70)); draw.polygon([tip,b1,b2],fill=(230,200,150)); draw.polygon([tip,(x+ux*7+nx*2.5,y+uy*7+ny*2.5),(x+ux*7-nx*2.5,y+uy*7-ny*2.5)],fill=RED)

def ease(t): return t*t*(3-2*t)
def polyline_part(pts,t):
    L=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)]; tot=sum(L); goal=tot*t; out=[pts[0]]
    for i,l in enumerate(L):
        if goal>=l: out.append(pts[i+1]); goal-=l
        else:
            r=goal/l if l else 0; out.append((pts[i][0]+(pts[i+1][0]-pts[i][0])*r, pts[i][1]+(pts[i+1][1]-pts[i][1])*r)); break
    return out

# kalıcı çizim katmanı
ink=Image.new("RGBA",(W,H),(0,0,0,0))
panel_y=[PANEL[1]+120]
frames_dir="frames"; os.makedirs(frames_dir,exist_ok=True)
for f in os.listdir(frames_dir): os.remove(os.path.join(frames_dir,f))
fn=[0]; audio=[]
def base():
    im=Image.new("RGB",(W,H),(250,250,247)); im.paste(Qs,(QX,QY))
    dd=ImageDraw.Draw(im); dd.rounded_rectangle(PANEL,radius=18,fill=(255,255,255),outline=(210,215,225),width=3)
    dd.text((PANEL[0]+30,PANEL[1]+25),"Çözüm",font=ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",44),fill=(31,78,121))
    return im
BASE=base()
def emit(tip=None, extra=None):
    im=BASE.copy(); im.paste(ink,(0,0),ink)
    if extra: im.paste(extra[0],extra[1],extra[0])
    if tip: pen(ImageDraw.Draw(im),*tip)
    im.save(f"{frames_dir}/{fn[0]:05d}.png"); fn[0]+=1

def act_frames(kind,arg,n):
    dr=ImageDraw.Draw(ink)
    if kind in("underline","arrow","trace","circle","box"):
        if kind=="underline": x0,y0,x1,y1=arg; pts=[P(x0,y0),P(x1,y1)]
        elif kind=="arrow": x0,y0,x1,y1=arg; pts=[P(x0,y0),P(x1,y1)]
        elif kind=="trace":
            if arg=="G1": pts=[P(152+19.58*c, 433-91*math.sin(2*math.pi*c/24)) for c in [i*0.25 for i in range(97)]]
            else: pts=[P(152+59.1*t, 786-93.5*math.cos(2*math.pi*t/8)) for t in [i*0.0833 for i in range(97)]]
        elif kind=="circle":
            cx,cy,r=arg; pts=[P(cx+r*1.35*math.cos(a), cy+r*math.sin(a)) for a in [ -2.2+i*2*math.pi*1.08/60 for i in range(61)]]
        elif kind=="box":
            x0,y0,x1,y1=last_write[0]; pts=[(x0-14,y0-6),(x1+14,y0-6),(x1+14,y1+6),(x0-14,y1+6),(x0-14,y0-6)]
        col=BLUE if kind=="box" else RED; wd=7 if kind!="trace" else 9
        prev=0
        for k in range(1,n+1):
            part=polyline_part(pts,ease(k/n))
            tmp=ink.copy(); td=ImageDraw.Draw(tmp)
            td.line(part,fill=col+((150,) if kind=="trace" else (255,)),width=wd,joint="curve")
            if kind=="arrow" and k==n:
                for (a,b) in ((pts[0],pts[1]),(pts[1],pts[0])):
                    ang=math.atan2(b[1]-a[1],b[0]-a[0])
                    for s in(+1,-1):
                        td.line([b,(b[0]-22*math.cos(ang+s*0.5),b[1]-22*math.sin(ang+s*0.5))],fill=col,width=wd)
            im=BASE.copy(); im.paste(tmp,(0,0),tmp); pen(ImageDraw.Draw(im),*part[-1]); im.save(f"{frames_dir}/{fn[0]:05d}.png"); fn[0]+=1
            if k==n: ink.paste(tmp,(0,0),tmp)
    elif kind in("write","note"):
        if kind=="write":
            ti=text_img(arg,HAND,GREEK,BLUE); x,y=PANEL[0]+50,panel_y[0]; panel_y[0]+=110
            last_write[0]=(x,y+10,x+ti.width,y+ti.height-8)
        else:
            cx,cy,s=arg; ti=text_img(s,HAND_S,GREEK_S,RED); x,y=P(cx,cy); x,y=int(x),int(y)
        for k in range(1,n+1):
            r=ease(k/n); wpx=max(1,int(ti.width*r)); part=ti.crop((0,0,wpx,ti.height))
            im=BASE.copy(); im.paste(ink,(0,0),ink); im.paste(part,(int(x),int(y)),part)
            pen(ImageDraw.Draw(im),x+wpx,y+ti.height*0.62); im.save(f"{frames_dir}/{fn[0]:05d}.png"); fn[0]+=1
        ink.paste(ti,(int(x),int(y)),ti)
last_write=[None]
t_total=0
for i,seg in enumerate(SEG):
    wav,dur=tts(i,seg["say"]); audio.append((wav,dur))
    seg_frames=int((dur+0.6)*FPS); acts=seg["acts"]
    # hareketler konuşmanın %15'inden başlayıp %85'inde bitsin
    lead=int(seg_frames*0.12); avail=int(seg_frames*0.78); per=max(12,avail//len(acts))
    for _ in range(lead): emit()
    for kind,arg in acts: act_frames(kind,arg,per)
    while fn[0] < sum(int((d+0.6)*FPS) for _,d in audio): emit()
for _ in range(FPS*2): emit()
# ses: her parçadan sonra 0.6 s sessizlik
with open("alist.txt","w") as f:
    for wav,dur in audio: f.write(f"file '{wav}'\nfile 'sil.wav'\n")
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","anullsrc=r=22050:cl=mono","-t","0.6","sil.wav"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","alist.txt","-ar","44100","voice.wav"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",f"{frames_dir}/%05d.png","-i","voice.wav",
                "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-c:a","aac","-b:a","128k","-shortest",sys.argv[1]],check=True)
print("kare:",fn[0],"süre:",round(fn[0]/FPS,1),"s")
