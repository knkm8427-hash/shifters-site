import numpy as np, math, random
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
random.seed(5)
W,H=1600,1200
NAVY=(24,32,120)
bg=Image.open('/tmp/press_bg.png').convert('RGB')
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
def circle(cx,cy,rx,ry,turns=1.03,steps=160):
    st=random.uniform(0,6.28); pts=[]
    for i in range(steps+1):
        t=st+turns*2*math.pi*i/steps; w=1+0.03*math.sin(3*t+1)+random.uniform(-0.003,0.003)
        pts.append((cx+rx*w*math.cos(t),cy+ry*w*math.sin(t)))
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(NAVY[0]/255,NAVY[1]/255,NAVY[2]/255,0.95); c.set_line_width(3.2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
circle(660,600,290,280); circle(940,600,290,280)
# TOGETHER 아래 손그림 물결 (첫 이미지와 같은 선)
x0,y0=742,668
c.set_line_width(3)
c.move_to(x0,y0+8); c.curve_to(x0+22,y0-8,x0+34,y0-2,x0+40,y0+6); c.curve_to(x0+46,y0+14,x0+56,y0-8,x0+72,y0-3)
c.curve_to(x0+84,y0+2,x0+90,y0+8,x0+100,y0+2); c.curve_to(x0+112,y0-4,x0+108,y0-2,x0+116,y0-3); c.stroke()
buf=np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4)[:,:,[2,1,0,3]].copy()
out=bg.convert('RGBA'); out.alpha_composite(Image.fromarray(buf,'RGBA')); out=out.convert('RGB')
d=ImageDraw.Draw(out)
f=ImageFont.truetype('/tmp/fnt/RobotoMono.ttf',30); f.set_variation_by_axes([400])
for txt,xy in [("MAKING",(520,585)),("BRAND",(520,628)),("TELLING",(1080,585)),("SHIFTERS",(1080,628)),("TOGETHER",(800,628))]:
    d.text(xy,txt,font=f,fill=NAVY,anchor="mm")
d.text((56,1110),"2026",font=f,fill=NAVY)
d.text((W-56,1110),"NOTE 01",font=f,fill=NAVY,anchor="ra")
out.save('/home/claude/shifters-site/src-next/image/column/01-two-works.jpg',quality=88)
out.resize((800,600)).save('/tmp/vl.jpg')
