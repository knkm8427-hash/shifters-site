"""칼럼 02 '2027년, 일곱 분과 깊게' 위 이미지. 손글씨 메모를 휴대폰에서 선택한 모습.
글꼴: Waiting for the Sunrise (Google Fonts, OFL)."""
from pathlib import Path
import math, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
ROOT=Path(__file__).resolve().parent.parent
random.seed(7)
S=3; W,H=1600*S,1200*S
PAPER=(246,244,238); SEL=(163,189,214); INK=(16,34,48); BLUE=(28,108,222)
F=ImageFont.truetype('/tmp/fnt/WaitingfortheSunrise.ttf',76*S)
# (문장, 가운데 x, 기준 y, 기울기)
LINES=[("We do our best work",730,373,1.7),("when we go deep. So in 2027,",800,463,-1.5),
       ("we will work with only",760,553,.5),("seven clients.",850,643,-1.9),
       ("Fewer brands, more care,",790,733,.9),("for a long time.",830,823,2.3)]
sel=Image.new('L',(W,H),0); ink=Image.new('L',(W,H),0); ds=ImageDraw.Draw(sel)
ends=[]
for text,cx,cy,a in LINES:
    words=text.split(' '); gaps=[random.randint(30,46)*S for _ in words]
    ws=[F.getlength(w) for w in words]; total=sum(ws)+sum(gaps[:-1])
    r=math.radians(a); cs,sn=math.cos(r),math.sin(r)
    def P(u,v): return (cx*S+u*cs-v*sn, cy*S+u*sn+v*cs)
    L,R=-total/2-12*S,total/2+14*S; T,B=-43*S,43*S
    ds.polygon([P(L,T),P(R,T),P(R,B),P(L,B)],fill=255)
    ends.append((P(L,T),P(L,B),P(R,T),P(R,B)))
    u=-total/2
    for w,wd,g in zip(words,ws,gaps):
        k=u; dv=random.uniform(-5,5)*S; tilt=random.uniform(-2.2,2.2)
        for i,c in enumerate(w):                       # 글자마다 조금씩 흔들리게
            t=Image.new('L',(200*S,200*S),0)
            ImageDraw.Draw(t).text((70*S,118*S),c,font=F,fill=255,anchor='ls',stroke_width=2)
            z=random.uniform(.96,1.05); t=t.resize((int(t.width*z),int(t.height*z)),Image.LANCZOS)
            px,py=70*S*z,118*S*z
            t=t.rotate(-(a+tilt+random.uniform(-1.6,1.6)),center=(px,py),resample=Image.BICUBIC)
            x,y=P(k,20*S+dv+random.uniform(-1.3,1.3)*S)
            box=(int(x-px),int(y-py)); reg=ink.crop((*box,box[0]+t.width,box[1]+t.height))
            ink.paste(ImageChops.lighter(reg,t),box)
            k+=F.getlength(w[:i+1])-F.getlength(w[:i])
        u+=wd+g
im=Image.new('RGB',(W,H),PAPER); R0=25*S
(a0,a1,_,_),(_,_,b0,b1)=ends[0],ends[-1]
h1=(a0[0]+1*S,a0[1]-R0+4*S); h2=(b1[0],b1[1]+R0-4*S)
sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
for x,y in (h1,h2): d.ellipse((x-R0,y-R0+6*S,x+R0,y+R0+6*S),fill=70)
im.paste((120,118,112),mask=sh.resize((W//6,H//6)).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC))
im.paste(SEL,mask=sel); im.paste(INK,mask=ink)
d=ImageDraw.Draw(im)
d.line((a0,a1),fill=BLUE,width=4*S); d.line((b0,b1),fill=BLUE,width=4*S)
for x,y in (h1,h2): d.ellipse((x-R0,y-R0,x+R0,y+R0),fill=BLUE)
im.resize((1600,1200),Image.LANCZOS).save(ROOT/'src-next/image/column/02-seven.jpg',quality=92)
