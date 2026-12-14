"""Ô Môn, 8 s at 30 fps. Rebuild from the p71 project inside Enki.
The .mlt and all its media travel together. The project does not need this script for playback.
"""
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

KIT = Path(__file__).resolve().parent
ED = KIT.parent
P71 = ED.parent
HTP = P71.parents[2]
NAME = KIT.name.removesuffix("-kit")
WORK = ED / "v2-work"
W, H, FPS, N = 1080, 1920, 30, 240
GOLD = "#ffca4e"
WHITE = "#fffefa"
HEAD = HTP / "brand/dong-phuc/fonts/BarlowCondensed-ExtraBold.ttf"
INTER = HTP / "video/fonts/Inter-Bold.ttf"
cv2.setNumThreads(4)


def unit(x):
    return max(0., min(1., x))


def ease(x):
    x = unit(x)
    return x*x*(3-2*x)


def out(x):
    return 1-(1-unit(x))**3


def canvas():
    return Image.new("RGBA", (W,H))


@lru_cache(None)
def source(file):
    return cv2.cvtColor(cv2.imread(str(file)), cv2.COLOR_BGR2RGB)


@lru_cache(None)
def shade():
    # Keep the faces of the doors at full exposure. Feather sky and apron into HTP navy.
    y, x = np.indices((H,W), np.float32)
    v = np.interp(np.arange(H), [0,270,435,510,580,720,845,1190,1310,1420,1540,1660,1790,1919],
                  [0,0,.02,.12,.34,.90,1,1,.97,.54,.21,.14,.04,0]).astype('float32')
    v = cv2.GaussianBlur(v[:,None], (1,151), 36)
    v = v * (1 - 0.09*((x-540)/540)**2)
    dark = np.array([4,15,28],np.float32)
    lift = np.exp(-((x-390)/825)**2 - ((y-500)/530)**2) + .5*np.exp(-((y-1370)/450)**2)
    dark = dark + lift[...,None]*np.array([8,24,37],np.float32)
    dark += np.random.default_rng(71).normal(0,1.18,(H,W,1)).astype('float32')
    a = np.repeat((v*255).round().astype('uint8')[:,:,None],3,axis=2)
    return a, cv2.convertScaleAbs(dark*(1-v[...,None]))


def camera(src, left, right, zoom, axis, drift=0):
    # Match the door lintel across the two job photos. Preserve the real proportions.
    (x0,y0),(x1,y1) = left,right
    (u,v),(u1,v1) = axis
    k = complex(u1-u,v1-v)/complex(x1-x0,y1-y0) * zoom
    r = complex(u,v) + (1-zoom)*complex(540-u,950-v) - k*complex(x0,y0) + drift
    mat = np.float64([[k.real,-k.imag,r.real],[k.imag,k.real,r.imag]])
    return cv2.warpAffine(source(src), mat, (W,H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def travel(f):
    return 1 + .132*(1-out(f/45)) + .038*ease((f-43)/64)


def reveal(f):
    a0 = ((155,972),(1066,982))
    z = travel(f)
    # The right post in the finished frame sits near the photo edge.
    if f<60:
        before = camera(ED/"01-truoc.jpg", (137,449), (875,487), z, a0)
        if f<=39:
            return before
    after = camera(ED/"02-sau.jpg", (145,449), (919,468), z, a0)
    if f>=60:
        return after
    # Sweep from the moving edge of the door. Only the photo plane is wiped.
    pos = -26 + 1132*ease((f-39)/21)
    col = np.arange(W) - pos
    a = np.clip(.5-col/10,0,1)
    mask = np.tile(np.round(a*255).astype(np.uint8)[None,:,None], (H,1,3))
    frame = cv2.add(cv2.multiply(after,mask,scale=1/255),cv2.multiply(before,255-mask,scale=1/255))
    glow = np.exp(-np.abs(col)/14)*.43 + np.clip(3.8-abs(col),0,1)
    return cv2.add(frame, np.tile(np.clip(glow[:,None]*[255,201,96],0,255).astype(np.uint8),(H,1,1)))


def footage(f):
    if f<105:
        frame = reveal(f)
    elif f<135:
        t=(f-105)/30
        frame = camera(P71/"07-bo-7m2-tuong-vang-lap.jpg",(132,367),(892,355),
                       1.15+.135*t, ((45,748),(1035,748)), 47+25*t)
    elif f<180:
        t=(f-135)/45
        frame = camera(P71/"05-bo-7m2-tuong-vang-dong.jpg",(107,435),(781,445),
                       1.117-.108*out(t), ((106,748),(974,748)))
    else:
        t=(f-180)/59
        frame = camera(ED/"02-sau.jpg",(145,449),(919,468),
                       1.125-.117*out(t), ((155,972),(1066,982)), 65*(1-out(t)))
    a, b = shade()
    return cv2.add(cv2.multiply(frame,a,scale=1/255),b)


@lru_cache(None)
def font(size,face=HEAD):
    return ImageFont.truetype(str(face),size)


def letterline(d, text, face, mid, y, spacing, fill):
    lengths = [face.getlength(c) for c in text]
    x = mid-(sum(lengths)+spacing*(len(text)-1))/2
    for c,l in zip(text,lengths):
        d.text((x,y),c,font=face,fill=fill,anchor="ls")
        x += l+spacing


def lockup():
    img=canvas()
    logo=Image.open(HTP/"brand/logo-htp-door-gold.png").convert("RGBA")
    logo.thumbnail((332,146),Image.Resampling.LANCZOS)
    img.alpha_composite(logo,((W-logo.width)//2,1460))
    return img


def location():
    img=canvas()
    d=ImageDraw.Draw(img)
    sym=Image.new("RGBA",(160,200))
    s=ImageDraw.Draw(sym)
    s.ellipse((8,5,152,149),fill=GOLD)
    s.polygon([(17,112),(80,195),(143,112)],fill=GOLD)
    s.ellipse((50,47,110,107),fill=(0,0,0,0))
    img.alpha_composite(sym.resize((35,44),Image.Resampling.LANCZOS),(305,206))
    letterline(d,"Ô MÔN, CẦN THƠ",font(38,INTER),567,242,3.4,WHITE)
    return img


def copy_layer(f):
    img=canvas()
    d=ImageDraw.Draw(img)
    if f<75:
        p=out((f+2)/11)
        letterline(d,"CỬA KÉO NGANG",font(95),540,366,3.5,WHITE)
        # The entire width is readable from frame zero.
        size=round(199+31*p)
        number=font(size)
        suffix=font(round(size*.63))
        digits="11,65"
        x=540-(number.getlength(digits)+25+suffix.getlength("m?"))/2
        d.text((x,564),digits,anchor="ls",font=number,fill=GOLD)
        d.text((x+number.getlength(digits)+25,564),"m?",anchor="ls",font=suffix,fill=GOLD)
    elif f<135:
        p=out((f-74)/10)
        letterline(d,"3 BỘ CỬA",font(90),540,372+round(12*(1-p)),3,WHITE)
        d.text((540,562+round(24*(1-p))),"HƠN 84 m²",font=font(round(169+15*p)),anchor="ms",fill=GOLD)
    elif f<180:
        p=out((f-134)/9)
        letterline(d,"CỬA KÉO",font(101),540,367,3,WHITE)
        d.text((540,542+round(25*(1-p))),"ĐÀI LOAN CÓ LÁ",font=font(141),anchor="ms",fill=GOLD)
    else:
        p=out((f-179)/9)
        d.text((540,287+round(20*(1-p))),"GỬI KÍCH THƯỚC",font=font(95),anchor="ms",fill=WHITE)
        d.text((540,400+round(20*(1-p))),"ĐỂ NHẬN BÁO GIÁ",font=font(95),anchor="ms",fill=WHITE)
    return img


def contact():
    img=canvas()
    d=ImageDraw.Draw(img)
    d.text((540,563),"0974 387 181",font=font(159),anchor="ms",fill=GOLD)
    return img


def dimension(f):
    img=canvas()
    t = out((f-4)/16)
    opacity = 1-ease((f-68)/7)
    if t<.08 or not opacity:
        return img
    # Gold dimension arrows follow the hanging track, not the upper roof beam.
    scale=3
    bar=Image.new("RGBA",(W*scale,185*scale))
    d=ImageDraw.Draw(bar)
    z=travel(f)
    cx=540+70.5*z
    cy=950+27*z-880
    dx=455.5*z*t
    def line(x,y,u,v,w,col):
        d.line(tuple(round(i*scale) for i in (x,y,u,v)),fill=col,width=w*scale)
    for w,col in ((9,(4,17,27,round(205*opacity))),(5,(255,202,78,round(255*opacity)))):
        line(cx-dx,cy-dx/91.1,cx+dx,cy+dx/91.1,w,col)
        if t < .995:
            continue
        for sign in (-1,1):
            x=cx+sign*dx
            y=cy+sign*dx/91.1
            line(x,y-21,x,y+21,w,col)
            for direction in (-1,1):
                line(x-sign*4,y,x-sign*24,y+direction*12,w,col)
    img.alpha_composite(bar.resize((W,185),Image.Resampling.LANCZOS),(0,880))
    return img


def proof():
    WORK.mkdir(exist_ok=True)
    brand, geo, tel = lockup(), location(), contact()
    grid=Image.new("RGB",(360*4,640*2))
    for i,f in enumerate([0,34,49,67,96,118,153,219]):
        im=Image.fromarray(footage(f)).convert("RGBA")
        for layer in [brand,geo if f<180 else tel,copy_layer(f),dimension(f) if f<75 else None]:
            if layer: im.alpha_composite(layer)
        grid.paste(im.resize((360,640),Image.Resampling.LANCZOS),(i%4*360,i//4*640))
    grid.save(WORK/"preview.jpg",quality=95)


def soundtrack():
    # Lily J, House 02. Shift from 123 to 120 BPM for frame-accurate cuts.
    from scipy.signal import butter, sosfilt
    sr=48000
    n=sr*N//FPS
    audio=subprocess.check_output(["ffmpeg","-v","error","-ss","5.890","-i",
        str(HTP/"video/music/mixkit-house-02.mp3"),"-af","asetrate=43024,aresample=48000",
        "-t","8.0","-ac","2","-f","f32le","-"])
    song=np.frombuffer(audio,"<f4").reshape(n,2).astype(float)
    t=np.arange(n)/sr
    # Soft air following the wipe, with a short metallic stop on its last frame.
    rng=np.random.default_rng(117)
    def air(low,high):
        noise=sosfilt(butter(2,[low,high],fs=sr,btype='bandpass',output="sos"),rng.normal(size=n))
        return noise/np.std(noise)
    swept=(air(200,1200)*.022 + air(1200,6000)*.009)*np.exp(-((t-1.716)/.165)**2)
    pan=np.clip((t-1.34)/.65,0,1)*1.13+.22
    fx=swept[:,None]*np.stack((np.cos(pan),np.sin(pan)),axis=1)
    def click(at,gain):
        dt=np.maximum(t-at,0)
        bell=sum(amp*np.sin(dt*hz*2*math.pi)*np.exp(-dt/decay) for amp,hz,decay in
                 [(1,588,.022),(.60,1280,.038),(.32,2510,.05)])
        return gain*(bell+air(2000,8000)*np.exp(-dt/.008)*(t>at))
    fx+=(click(.707,.028)+click(1.988,.038))[:,None]
    mix=song+fx
    mix*=np.minimum(1,t/.012)[:,None]
    mix*=np.cos(np.clip((t-7.51)/.49,0,1)*np.pi/2)[:,None]**2
    subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(sr),"-ac","2","-i","-",
                    "-af","loudnorm=I=-15.5:TP=-1.8:LRA=9,aresample=48000","-c:a","pcm_s16le",
                    str(KIT/"music.wav")],input=mix.astype("<f4").tobytes(),check=True)


def clip(path,start,stop,fn,alpha=False):
    codec=(["-c:v","qtrle","-pix_fmt","argb"] if alpha else
           ["-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
            "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
            "-c:v","libx264","-threads","5","-preset","fast","-crf","14","-g","30"])
    with subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt",
             "rgba" if alpha else "rgb24","-s","1080x1920","-r","30","-i","-","-an",
             *codec,str(path)],stdin=subprocess.PIPE) as p:
        for f in range(start,stop):
            p.stdin.write(fn(f).tobytes())
    if p.returncode:
        raise RuntimeError(path)
    print(path.name, stop-start, "frames")


def project():
    from xml.etree import ElementTree as ET
    sys.path.insert(0,str(HTP/"video"))
    import editor
    mlt=KIT/(NAME+".mlt")
    if mlt.exists() and "Shotcut version" in mlt.read_text(encoding="utf-8"):
        raise SystemExit("Keep the Shotcut edits. Rename the kit before rebuilding.")
    shots=[("01-reveal",0,105),("02-install",105,135),("03-closed",135,180),("04-hero",180,N)]
    titles=[("hook",0,75),("area",75,135),("product",135,180),("quote",180,N)]
    parts=[]
    for name,start,stop in shots:
        path=KIT/(name+".mp4")
        clip(path,start,stop,footage)
        parts.append((path,stop-start))
    layers=[]
    for name,start,stop in titles+[("width",0,75)]:
        path=KIT/(name+".mov")
        clip(path,start,stop,dimension if name=="width" else copy_layer,True)
        layers.append((path,start,stop))
    for name,layer,start,stop in [("htp",lockup,0,N),("location",location,0,180),("phone",contact,180,N)]:
        path=KIT/(name+".png")
        layer().save(path)
        layers.append((path,start,stop))
    soundtrack()
    editor.shotcut(mlt,parts,layers,KIT/"music.wav",N)
    # Use alpha video producers for moving text and the tracking measurement.
    doc=ET.parse(mlt)
    durations={p.name:b-a for p,a,b in layers}
    for producer in doc.iter("producer"):
        props={v.get("name"):v for v in producer.findall("property")}
        file=props["resource"].text
        if file.endswith(".mov"):
            props["mlt_service"].text="avformat"
            props["length"].text=str(durations[file])
            producer.set("out",str(durations[file]-1))
    doc.write(mlt,encoding="utf-8",xml_declaration=True)
    print(mlt)
    return mlt


def export(mlt):
    melt=Path.home()/"AppData/Local/Programs/Shotcut/melt.exe"
    if not melt.exists():
        print("Open the .mlt file and export from Shotcut.")
        return
    target=ED/(NAME+".mp4")
    subprocess.run([str(melt),"-profile","vertical_hd_30","-silent",str(mlt),"-consumer",
                    "avformat:"+str(target),"f=mp4","vcodec=libx264","preset=medium","crf=15",
                    "pix_fmt=yuv420p","progressive=1","acodec=aac","ab=192k","ar=48000",
                    "channels=2","movflags=+faststart","real_time=-2","threads=5"],check=True)
    print(target)


if __name__=="__main__":
    if "proof" in sys.argv:
        proof()
    else:
        export(project())
