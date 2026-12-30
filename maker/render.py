import sys,json,math,glob,os,re,subprocess,wave
import numpy as np,cv2,cairocffi as C
from PIL import Image,ImageDraw,ImageFont,ImageOps
from data import V
from pics import P
from dl import F as LIB
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30; PW,PH=1240,2204
def hx(s): return tuple(int(s[i:i+2],16) for i in (1,3,5))
def font(f,s,w=None):
    x=ImageFont.truetype(f"fonts/{f}.ttf",s,layout_engine=ImageFont.Layout.RAQM)
    if w: x.set_variation_by_axes([w])
    return x
FIX={"पाकीज़ा।":["पाकीज़ा।"],"जरा":["ज़रा"],"आवाजें":["आवाज़ें"],"आवाजों":["आवाज़ों"],"रफी":["रफ़ी"],"रफी।":["रफ़ी।"],"सफर,":["सफ़र,"],"खत्म।":["ख़त्म।"],"खामोशी":["ख़ामोशी"],"हफ्ते":["हफ़्ते"],"नजरें":["नज़रें"],"जिंदगी":["ज़िंदगी"],"देवानंद":["देव","आनंद"],"गरेवाल":["ग्रेवाल"],"मुगले":["मुग़ल-ए-"],"आजम।":["आज़म।"],"बीआर":["बी.आर."],"एब्सोल्यूटली।":["Absolutely!"],"जंजीर।":["ज़ंजीर।"],"इज़हार":["इज़हार"],"थी!":["थीं!"]}
def words(n,dur):
    FIXN={U.normalize('NFD',k):v for k,v in FIX.items()}
    o=[]
    for t,a,b in json.load(open(f"words/v{n}.json")):
        p=FIXN.get(U.normalize('NFD',t),[t]); d=(b-a)/len(p)
        for i,x in enumerate(p): o.append([x,(a+i*d)/1000,(a+(i+1)*d)/1000])
    return o
import unicodedata as U
strip=lambda s:U.normalize("NFD",re.sub(r"[।,?!.:]","",s))
def beats(n,ws):
    r=[];k=0
    for a,*rest in V[n]["beats"]:
        q=[strip(x) for x in a.split()];j=next((i for i in range(k,len(ws)) if [strip(w[0]) for w in ws[i:i+len(q)]]==q),None)
        assert j is not None,(n,a,k)
        r.append((0 if not r else max(0,ws[j][1]-.05),*rest)); k=j+1
    return r
def bg(kind,pal):
    d,m,a,l=[tuple(v/255 for v in hx(p)) for p in pal]
    s=C.ImageSurface(C.FORMAT_RGB24,PW,PH);c=C.Context(s);cx,cy=PW/2,860
    def rad(c0,c1,r=1500,y=cy):
        g=C.RadialGradient(cx,y,60,cx,y,r);g.add_color_stop_rgb(0,*c0);g.add_color_stop_rgb(1,*c1);c.set_source(g);c.paint()
    rad(m,d)
    if kind=="sun":
        for i in range(24):
            t=i*math.pi/12;c.move_to(cx,cy);c.line_to(cx+2400*math.cos(t),cy+2400*math.sin(t));c.line_to(cx+2400*math.cos(t+.131),cy+2400*math.sin(t+.131));c.close_path()
        g=C.RadialGradient(cx,cy,200,cx,cy,1500);g.add_color_stop_rgba(0,*a,.42);g.add_color_stop_rgba(1,*a,.05);c.set_source(g);c.fill()
    elif kind=="spot":
        rad(d,tuple(v*.35 for v in d))
        for x0,x1 in((-60,cx-90),(PW+60,cx+90)):
            c.move_to(x0,-80);c.line_to(x1-480,1500);c.line_to(x1+480,1500);c.close_path()
            g=C.LinearGradient(0,0,0,1500);g.add_color_stop_rgba(0,*l,.55);g.add_color_stop_rgba(1,*a,.08);c.set_source(g);c.fill()
        c.save();c.translate(cx,1510);c.scale(1,.16);c.arc(0,0,620,0,7);c.restore();c.set_source_rgba(*a,.28);c.fill()
    elif kind=="bulb":
        for r in range(2):
            i=70+r*0
        x0,y0,w,h=95,330,PW-190,1040
        c.rectangle(x0,y0,w,h);c.set_source_rgba(*d,.75);c.fill_preserve();c.set_source_rgb(*a);c.set_line_width(10);c.stroke()
        pts=[(x0+i*w/14,y) for i in range(15) for y in(y0,y0+h)]+[(x,y0+i*h/14) for i in range(1,14) for x in(x0,x0+w)]
        for x,y in pts:
            g=C.RadialGradient(x,y,2,x,y,52);g.add_color_stop_rgba(0,*l,.9);g.add_color_stop_rgba(.35,*a,.55);g.add_color_stop_rgba(1,*a,0);c.set_source(g);c.arc(x,y,52,0,7);c.fill()
            c.set_source_rgb(*l);c.arc(x,y,15,0,7);c.fill()
    elif kind=="film":
        c.save();c.translate(cx,cy);c.rotate(-.07)
        c.rectangle(-900,-560,1800,1120);c.set_source_rgb(.04,.03,.04);c.fill()
        c.rectangle(-900,-430,1800,860);g=C.LinearGradient(0,-430,0,430);g.add_color_stop_rgb(0,*m);g.add_color_stop_rgb(1,*d);c.set_source(g);c.fill()
        for i in range(-9,10):
            for y in(-528,462):
                c.rectangle(i*96-26,y,52,66);c.set_source_rgba(*l,.85);c.fill()
        c.restore()
    else:
        n=17
        for i in range(n):
            x=i*PW/n;g=C.LinearGradient(x,0,x+PW/n,0);g.add_color_stop_rgb(0,*tuple(v*.6 for v in d));g.add_color_stop_rgb(.45,*m);g.add_color_stop_rgb(1,*tuple(v*.6 for v in d));c.set_source(g);c.rectangle(x,0,PW/n+1,PH);c.fill()
        c.rectangle(0,0,PW,152);c.set_source_rgb(*m);c.fill()
        for i in range(5):
            c.arc(PW/4*i,150,PW/8+14,0,math.pi);c.set_source_rgb(*m);c.fill_preserve();c.set_source_rgb(*a);c.set_line_width(12);c.stroke()
        g=C.RadialGradient(cx,cy,200,cx,cy,1300);g.add_color_stop_rgba(0,0,0,0,.0);g.add_color_stop_rgba(1,0,0,0,.6);c.set_source(g);c.paint()
    g=C.LinearGradient(0,1200,0,PH);g.add_color_stop_rgba(0,0,0,0,0);g.add_color_stop_rgba(.5,0,0,0,.45);g.add_color_stop_rgba(1,0,0,0,.7);c.set_source(g);c.paint()
    return np.frombuffer(s.get_data(),np.uint8).reshape(PH,s.get_stride()//4,4)[:,:PW,2::-1].copy()
def photo(spec,pal):
    k,_,cx=spec.partition(":")
    im=ImageOps.exif_transpose(Image.open(f"lib/{k}.jpg")).convert("RGB")
    im=ImageOps.fit(im,(PW,PH),Image.LANCZOS,centering=(float(cx or .5),.45))
    a=np.asarray(im).astype(np.float32)/255;g=a@np.float32([.3,.59,.11])
    d,m,l=[np.float32(hx(pal[i]))/255 for i in (0,1,3)]
    t=np.where(g[...,None]<.5,d*.5+(m-d*.5)*g[...,None]*2,m+(l-m)*(g[...,None]*2-1))
    mix=.12 if k in("mohur1","jhumka1") else .6 if a.mean()>.6 else .22
    a=(a*(1-mix)+t*mix)
    if a.mean()>.5: a*=.5/a.mean()
    a=np.clip((a-.5)*1.12+.5,0,1)
    y=np.linspace(0,1,PH)[:,None];x=np.linspace(-1,1,PW)[None]
    sh=(1-.38*np.clip((.42-y)/.3,0,1)-.62*np.clip((y-.52)/.25,0,1))*(1-.28*x**2)
    return (a*np.clip(sh,.12,1)[...,None]*255).astype(np.uint8)
def textlayer(lines,small,pal,photo):
    im=Image.new("RGBA",(W,1240),(0,0,0,0));dr=ImageDraw.Draw(im)
    a,l,d=hx(pal[2]),hx(pal[3]),hx(pal[0]); base=190 if photo else (205 if len(lines)>2 else 235)
    s=base
    while max(dr.textlength(t,font("Rozha",s)) for t in lines)>860: s-=6
    f=font("Rozha",s);lh=int(s*1.22);sf=font("Baloo2",62 if not photo else 58,700)
    tot=lh*len(lines)+(110 if small else 0);y=(130 if photo else 620-tot//2)
    for i,t in enumerate(lines):
        x=W/2;yy=y+i*lh+lh//2
        dr.text((x+7,yy+9),t,font=f,fill=(0,0,0,170),anchor="mm",stroke_width=6,stroke_fill=(0,0,0,170))
        dr.text((x,yy),t,font=f,fill=(a if i%2==0 else l)+(255,),anchor="mm",stroke_width=5,stroke_fill=d+(255,))
    if small and small!="✂":
        w=dr.textlength(small,font=sf);yy=y+lh*len(lines)+66
        dr.rounded_rectangle((W/2-w/2-34,yy-48,W/2+w/2+34,yy+48),24,fill=l+(255,));dr.text((W/2,yy+4),small,font=sf,fill=d+(255,),anchor="mm")
    return np.asarray(im)
REAL={"regal":"असली जगह: रीगल सिनेमा, मुंबई","char":"असली जगह: चारमीनार, हैदराबाद","pahal":"असली जगह: पहलगाम, कश्मीर","marine":"असली जगह: मरीन ड्राइव, मुंबई","tulip":"असली जगह: केउकेनहॉफ़, हॉलैंड","mazar":"असली जगह: मज़ार-ए-शरीफ़","buz":"बुज़कशी की पुरानी तस्वीर","rama":"असली जगह: रामनगर, कर्नाटक","toy":"असली टॉय ट्रेन: दार्जिलिंग","qutb":"असली जगह: क़ुतुब मीनार, दिल्ली","udai":"असली जगह: उदयपुर","gul3":"असली होटल: हाईलैंड्स पार्क, गुलमर्ग","gul":"असली जगह: गुलमर्ग","shik":"असली जगह: डल झील, श्रीनगर","dal":"असली जगह: डल झील, श्रीनगर","bhuj1":"असली जगह: भुज, गुजरात"}
def real(k): return REAL.get(k) or REAL.get(k.rstrip("0123456789"))
def credit(l,p):
    if not p: return l
    _,_,by,lic=LIB[p.split(":")[0]];im=Image.fromarray(l.copy());dr=ImageDraw.Draw(im)
    rl=real(p.split(":")[0])
    if rl:
        lf=font("Baloo2",42,700);w=dr.textlength(rl,font=lf);dr.rounded_rectangle((W/2-w/2-24,1022,W/2+w/2+24,1088),18,fill=(0,0,0,165));dr.text((W/2,1057),rl,font=lf,fill=(255,255,255,255),anchor="mm")
    dr.text((W/2,1120),f"{'फ़ोटो' if rl else 'प्रतीकात्मक फ़ोटो'}: {by} / Wikimedia Commons ({lic})",font=font("Baloo2",28,500),fill=(255,255,255,190),anchor="mm",stroke_width=2,stroke_fill=(0,0,0,150));return np.asarray(im)
def caps(ws):
    g=[];cur=[]
    for w in ws:
        cur.append(w)
        if len(cur)>=4 or re.search(r"[।?!,]$",w[0]) : g.append(cur);cur=[]
    if cur:g.append(cur)
    out=[]
    for x in g:
        if out and len(x)==1 and len(out[-1])<4 and not re.search(r"[।?!]$",out[-1][-1][0]): out[-1]+=x
        else: out.append(x)
    return out
CF=None
def capimg(g,k,pal):
    f=font("Baloo2",92,800);im=Image.new("RGBA",(W,300),(0,0,0,0));dr=ImageDraw.Draw(im);sp=24
    ws=[dr.textlength(w[0],font=f) for w in g];rows=[[]];cw=0
    for i,x in enumerate(ws):
        if rows[-1] and cw+x>900: rows.append([]);cw=0
        rows[-1].append(i);cw+=x+sp
    for r,row in enumerate(rows):
        x=W/2-(sum(ws[i] for i in row)+sp*(len(row)-1))/2;y=80+r*118
        for i in row:
            dr.text((x,y),g[i][0],font=f,fill=(hx(pal[2]) if i==k else (255,255,255))+(255,),anchor="lm",stroke_width=11,stroke_fill=(0,0,0,255));x+=ws[i]+sp
    return np.asarray(im)
def over(fr,l,y0):
    h=l.shape[0];y1=max(0,y0);y2=min(H,y0+h);l=l[y1-y0:y2-y0]
    ys=np.where(l[...,3].any(1))[0]
    if len(ys)==0:return
    a,b=ys[0],ys[-1]+1;l=l[a:b];r=fr[y1+a:y1+b]
    al=cv2.merge([l[...,3]]*3);r[:]=cv2.add(cv2.multiply(r,255-al,scale=1/255),cv2.multiply(l[...,:3].copy(),al,scale=1/255))
def badge(n,pal):
    im=Image.new("RGBA",(W,120),(0,0,0,0));dr=ImageDraw.Draw(im);f=font("Baloo2",44,700);t=f"एंटरटेन टाइम  •  किस्सा {n}"
    w=dr.textlength(t,font=f);dr.rounded_rectangle((W/2-w/2-30,18,W/2+w/2+30,92),37,fill=(0,0,0,150));dr.text((W/2,58),t,font=f,fill=(255,255,255,255),anchor="mm");return np.asarray(im)
class Film:
    def __init__(s,n):
        s.n=n;s.pal=V[n]["pal"];w=wave.open(f"audio/v{n}.wav");s.dur=w.getnframes()/w.getframerate()+.6
        s.ws=words(n,s.dur);s.bt=beats(n,s.ws);s.pl=[];s.tx=[]
        for i,(t,lines,small,ph,kind) in enumerate(s.bt):
            p=P.get(n) and P[n][i];s.pl.append(photo(p,s.pal) if p else bg(kind,s.pal));s.tx.append(credit(textlayer(lines,small,s.pal,bool(p)),p))
        s.cp=caps(s.ws);s.cache={};s.bd=badge(n,s.pal);rng=np.random.default_rng(1)
        s.gr=[cv2.resize(rng.integers(0,20,(H//2,W//2),np.uint8),(W,H)) for _ in range(6)];s.gr=[cv2.merge([g]*3) for g in s.gr]
    def frame(s,i):
        t=i/FPS;k=max(j for j,b in enumerate(s.bt) if b[0]<=t+1e-6);t0=s.bt[k][0];e=s.bt[k+1][0] if k+1<len(s.bt) else s.dur
        u=t-t0;q=u/max(.1,e-t0);z=(1.0+.09*q) if k%2==0 else (1.09-.09*q);z+=.12*math.exp(-u*14);z*=W/PW*1.03
        dx=(12*math.sin(k*2+q*2));M=np.float32([[z,0,W/2-z*PW/2+dx],[0,z,H/2-z*PH/2]])
        fr=cv2.warpAffine(s.pl[k],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        l=s.tx[k];p=min(1,u/.22) if k else 1
        if p<1:
            sc=1+.35*(1-p)**2-.0;l=cv2.warpAffine(l,np.float32([[sc,0,W/2*(1-sc)],[0,sc,620*(1-sc)]]),(W,1240));l[...,3]=(l[...,3]*p).astype(np.uint8)
        over(fr,l,160)
        g=[c for c in s.cp if c[0][1]<=t+.03]
        if g:
            c=g[-1];gi=len(g)-1;wi=max([j for j,w in enumerate(c) if w[1]<=t+.03] or [0])
            if (gi,wi) not in s.cache: s.cache={(gi,wi):capimg(c,wi,s.pal)}
            over(fr,s.cache[(gi,wi)],1330)
        over(fr,s.bd,150)
        cv2.add(fr,s.gr[i%6],fr)
        if k and u<.1: cv2.addWeighted(fr,1-.5*(1-u/.1),np.full_like(fr,255),.5*(1-u/.1),0,fr)
        return fr
def sound(f):
    sr=48000;N=int(f.dur*sr);t=np.arange(N)/sr
    w=wave.open(f"audio/v{f.n}.wav");v=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
    v=np.repeat(v,2)[:N];v=np.pad(v,(0,N-len(v)));v=np.convolve(v,[.25,.5,.25],"same");v*=.8/max(.01,np.abs(v).max())
    m=np.zeros(N);sa=[138.6,130.8,146.8,138.6][f.n%4]
    st=0;pat=[.75,1,1,.5];i=0;rng=np.random.default_rng(f.n)
    while st<f.dur:
        fr=sa*pat[i%4];a=int(st*sr);L=min(N-a,int(3.2*sr));x=np.arange(L)/sr
        m[a:a+L]+=sum(np.sin(2*np.pi*fr*h*x+rng.random()*6)*np.exp(-x*(.7+.18*h))/h**.8 for h in range(1,9))*np.minimum(1,x/.02)*.035
        st+=.85;i+=1
    for b in f.bt[1:]:
        a=int(b[0]*sr);L=min(N-a,int(.5*sr));x=np.arange(L)/sr
        m[a:a+L]+=.30*np.sin(2*np.pi*(60*x+45/18*(1-np.exp(-18*x))))*np.exp(-x*9)
    m*=np.minimum(1,(f.dur-t)/.6);o=np.clip(v+m,-1,1);wo=wave.open(f"out/v{f.n}.wav","w");wo.setparams((1,2,sr,0,"NONE",""));wo.writeframes((o*32000).astype(np.int16).tobytes());wo.close()
if __name__=="__main__":
    n=int(sys.argv[1]);f=Film(n)
    if len(sys.argv)>2:
        ims=[cv2.resize(f.frame(int((b[0]+.8)*FPS)),(270,480),interpolation=cv2.INTER_AREA) for b in f.bt];Image.fromarray(np.hstack(ims)).save(f"out/s{n}.png");sys.exit()
    sound(f);o=f"out/{n:02d}-{V[n]['name']}.mp4";tmp=o[:-4]+".tmp.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",f"out/v{n}.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:v","libx264","-vf","hqdn3d=3:2:6:6","-preset","veryfast","-crf","24","-maxrate","5M","-bufsize","10M","-threads","1","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",tmp],stdin=subprocess.PIPE)
    for i in range(int(f.dur*FPS)): p.stdin.write(f.frame(i).tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(tmp,o);print(o)
