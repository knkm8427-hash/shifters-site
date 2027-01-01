"""칼럼 02 '한 분 한 분' 위 이미지. 흰 종이에 테이프로 붙인 감사 문구 (직접 그린 콜라주)."""
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent.parent
W,H=1600,1200; S=2
rng=np.random.default_rng(27)
FONT='/usr/share/fonts/opentype/inter/Inter-Medium.otf'
def noise(w,h,cell):
    n=rng.random((max(2,h//cell+2),max(2,w//cell+2))).astype(np.float32)
    return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
cw,ch=W*S,H*S
c=np.full((ch,cw),.985,np.float32)
yy,xx=np.mgrid[0:ch,0:cw].astype(np.float32)
c-=.13*np.clip((yy/ch-.55)*1.6+(.45-xx/cw)*.9,0,1)**1.5            # 왼쪽 아래 그늘
c-=.022*noise(cw,ch,500); c-=.014*noise(cw,ch,7)                     # 종이 결
def warp(layer,x,y,a):
    """작은 조각을 (x,y) 중심, a도 기울여 큰 화면에 놓는다."""
    h,w=layer.shape
    M=cv2.getRotationMatrix2D((w/2,h/2),a,1); M[0,2]+=x*S-w/2; M[1,2]+=y*S-h/2
    return cv2.warpAffine(layer,M,(cw,ch),flags=cv2.INTER_LINEAR)
def tape(x,y,w,h,a=0,dark=.12):
    global c
    w*=S;h*=S;p=30
    m=np.zeros((h+2*p,w+2*p),np.float32)
    def end(x0,amp):
        k=np.cumsum(rng.normal(0,1,h//9+2)); k-=np.linspace(k[0],k[-1],len(k)); k=k/(abs(k).max()+1e-6)*amp+rng.normal(0,1.6,len(k))
        return [(x0+v,p+i*h/(len(k)-1)) for i,v in enumerate(k)]
    poly=end(p,7)+end(p+w,9)[::-1]
    cv2.fillPoly(m,[np.array(poly,np.int32)],1.0,cv2.LINE_AA)
    er=cv2.erode(m,np.ones((5,5))); edge=np.clip(m-er,0,1)
    hh,ww=m.shape
    tex=.62+.5*noise(ww,hh,120)+.22*noise(ww,hh,9)+.18*np.repeat(noise(ww,8,5)[:1],hh,0)
    for _ in range(rng.integers(1,4)):                               # 접힌 주름
        q=rng.integers(p,p+w); cv2.line(tex,(int(q),p),(int(q+rng.integers(-50,50)),p+h),float(1.35 if rng.random()<.5 else .5),2,cv2.LINE_AA)
    sh=cv2.GaussianBlur(m,(0,0),7)*(1-m)
    c*=1-warp(m*tex*dark+edge*.10*noise(ww,hh,40)+sh*.05,x,y,a)
def words(t,x,y,size=66,a=0,wear=.35,under=False):
    """글자의 왼쪽 가운데가 (x,y). wear 만큼 인쇄가 벗겨진다."""
    global c
    f=ImageFont.truetype(FONT,size*S); w=int(f.getlength(t))+80; h=int(size*S*1.9)
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((40,h/2),t,font=f,fill=255,anchor='lm')
    m=np.asarray(im,np.float32)/255
    m=cv2.GaussianBlur(m,(0,0),1.3); m=np.clip((m-.5)*3.2+.5,0,1)
    band=noise(w,h,46)*.6+noise(w,h,11)*.4
    chip=np.clip((band-(1-wear*.62))*14,0,1)
    m*=1-chip*.92
    gh=np.roll(m,(5,-7),(0,1)); m=np.maximum(m,cv2.GaussianBlur(gh,(0,0),4)*.16)
    cx=x+(w-80)/2/S
    c*=1-.96*np.clip(warp(m,cx,y,a),0,1)
    if under:
        u=np.zeros((90,w),np.float32); n=60; xs=np.linspace(44,w-34,n)
        ys=46+np.cumsum(rng.normal(0,.9,n))+np.linspace(0,-7,n)
        for i in range(n-1):
            th=int(9+5*np.sin(i/n*3.1)+rng.normal(0,1)); cv2.line(u,(int(xs[i]),int(ys[i])),(int(xs[i+1]),int(ys[i+1])),1.0,max(5,th),cv2.LINE_AA)
        cv2.line(u,(int(w*.35),58),(int(w*.72),54),1.0,6,cv2.LINE_AA)
        c*=1-.97*warp(u,cx,y+size*.60,a)
def scuff(x,y,w,h,n):
    """테이프를 떼어낸 자리에 남은 잉크 가루. 작은 알갱이가 몰려 있다."""
    global c
    w*=S;h*=S;g=noise(w,h,3); env=noise(w,h,60)*np.exp(-((np.linspace(-1,1,h)[:,None]*1.6)**2))
    env=env*np.sin(np.linspace(0,np.pi,w))[None]
    m=np.clip((g*env-(.60-n/400))*9,0,1).astype(np.float32)
    c*=1-.8*warp(cv2.GaussianBlur(m,(0,0),.9),x+w/S/2,y+h/S/2,0)
# 1. Thank you / for staying.
tape(470,232,420,104,-1.2,.10); tape(660,300,470,96,.8,.13); tape(905,318,250,120,2,.07)
words("Thank you",300,226,76,-1.2,.30,True); words("for being",500,306,70,.6,.55); words("with us.",770,322,70,1.2,.35)
scuff(830,210,220,60,26)
# 2. I remember each one of you.
tape(1000,560,520,104,.7,.13); tape(880,640,430,92,-.8,.15); tape(1180,655,460,104,1.4,.10); tape(1390,690,260,96,-1.5,.07)
words("I remember",800,556,74,.7,.40); words("each and",720,622,74,-.8,.55); words("every one",960,640,74,1.0,.30,True); words("of you.",1275,690,74,-1.2,.35)
scuff(1180,715,200,50,24)
# 3. Truly, thank you.
tape(330,880,330,110,1,.17); tape(480,960,480,100,-1,.15); tape(290,1010,340,96,2,.11); tape(740,985,300,120,1.5,.08)
words("Truly,",235,876,74,1,.45); words("thank you",330,950,74,-1,.35); words("so much.",540,1004,74,.6,.50)
scuff(560,1040,260,60,26); 
tape(1330,190,190,96,4,.045)
c=cv2.resize(c,(W,H),interpolation=cv2.INTER_AREA)
c=np.clip((c-.03)*1.05,0,1)
c+=rng.normal(0,.016,c.shape)
im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).convert('RGB')
im.save(ROOT/'src-next/image/column/02-thank-you.jpg',quality=88)
