import numpy as np, cv2, math, random
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
random.seed(3); np.random.seed(3)
W,H=1600,1200
# 어둡고 자글자글한 흑백 배경 (인물 없이 빛과 그림자만)
low=np.random.rand(6,8).astype(np.float32)
low=cv2.resize(low,(W,H),interpolation=cv2.INTER_CUBIC)
low=cv2.GaussianBlur(low,(0,0),120)
low=(low-low.min())/(low.max()-low.min())
yy,xx=np.mgrid[0:H,0:W]
vign=1-0.55*(((xx-W*0.55)/W)**2+((yy-H*0.45)/H)**2)*2.2
base=(55+95*low)*vign
base=np.clip(base,25,200).astype(np.uint8)
n=np.zeros((H,W),np.uint8); cv2.randn(n,128,26)
img=cv2.addWeighted(base,1,n,1,-128)
img=cv2.GaussianBlur(img,(0,0),0.6)
pil=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_GRAY2RGB))
# 빨간 사인펜 원 두 개 (벤다이어그램)
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
def circle(cx,cy,rx,ry,turns=1.03,steps=160):
    st=random.uniform(0,6.28); pts=[]
    for i in range(steps+1):
        t=st+turns*2*math.pi*i/steps; w=1+0.035*math.sin(3*t+1)+random.uniform(-0.004,0.004)
        pts.append((cx+rx*w*math.cos(t),cy+ry*w*math.sin(t)))
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(0.62,0.08,0.07,0.95); c.set_line_width(5.5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
circle(650,600,300,285); circle(950,600,300,285)
# '함께' 밑줄 (흰색)
c.set_source_rgba(0.96,0.96,0.95,0.95); c.set_line_width(3)
c.move_to(752,656); c.curve_to(780,659,822,655,850,657); c.stroke()
buf=np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4)[:,:,[2,1,0,3]].copy()
out=pil.convert('RGBA'); out.alpha_composite(Image.fromarray(buf,'RGBA')); out=out.convert('RGB')
d=ImageDraw.Draw(out)
pen=ImageFont.truetype('/tmp/fnt/NanumPen.ttf',64)
penS=ImageFont.truetype('/tmp/fnt/NanumPen.ttf',46)
WHITE=(244,244,242)
d.text((510,590),"만드는 일",font=pen,fill=WHITE,anchor="mm")
d.text((1090,590),"전하는 일",font=pen,fill=WHITE,anchor="mm")
d.text((800,620),"함께",font=pen,fill=WHITE,anchor="mm")
d.text((510,650),"BRAND",font=penS,fill=WHITE,anchor="mm")
d.text((1090,650),"SHIFTERS",font=penS,fill=WHITE,anchor="mm")
out.save('/home/claude/shifters-site/src-next/image/column/01-two-works.jpg',quality=88)
out.resize((800,600)).save('/tmp/vd.jpg')
