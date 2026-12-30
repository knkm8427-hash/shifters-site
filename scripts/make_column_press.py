import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import cairocffi as cairo, math
W,H=1600,1200
NAVY=(24,32,120)
k=cv2.imread('/home/claude/shifters-site/src/image/shifters-keys.webp',cv2.IMREAD_GRAYSCALE)
# 키캡 사진을 크게 잘라 흐린 흰 형태로 (원본 사진 = 쉬프터즈 소유 이미지)
crop=k[120:1020,180:1080]
crop=cv2.resize(crop,(int(W*1.3),int(W*1.3)))
M=cv2.getRotationMatrix2D((crop.shape[1]/2,crop.shape[0]/2),-18,1)
crop=cv2.warpAffine(crop,M,(crop.shape[1],crop.shape[0]),borderValue=235)
crop=crop[200:200+H,150:150+W]
L=140; kern=np.zeros((L,L),np.float32); cv2.line(kern,(0,L//2+30),(L-1,L//2-30),1,1); kern/=kern.sum()
b=cv2.filter2D(crop,-1,kern); b=cv2.GaussianBlur(b,(0,0),14)
b=cv2.convertScaleAbs(b,alpha=0.45,beta=150)   # 밝고 흐리게
# 가는 픽셀 노이즈 (레퍼런스의 디지털 그레인)
small=cv2.resize(b,(W//3,H//3),interpolation=cv2.INTER_AREA)
n=np.zeros(small.shape,np.uint8); cv2.randn(n,128,6); small=cv2.addWeighted(small,1,n,1,-128)
b=cv2.resize(small,(W,H),interpolation=cv2.INTER_NEAREST)
n=np.zeros(b.shape,np.uint8); cv2.randn(n,128,7); b=cv2.addWeighted(b,1,n,1,-128)
rgb=cv2.cvtColor(b,cv2.COLOR_GRAY2RGB)
rgb=cv2.addWeighted(rgb,1,np.full_like(rgb,(232,230,236)),0,0)
img=Image.fromarray(rgb)
img.save('/tmp/press_bg.png')
d=ImageDraw.Draw(img)
f=ImageFont.truetype('/tmp/fnt/RobotoMono.ttf',30); f.set_variation_by_axes([400])
def spread(words,y,x0=56,x1=W-56):
    ws=[d.textlength(w,font=f) for w in words]
    gap=(x1-x0-sum(ws))/(len(words)-1); x=x0
    for w,wd in zip(words,ws):
        d.text((x,y),w,font=f,fill=NAVY); x+=wd+gap
spread(["PRESS","THE","SHIFT","KEY"],590)
spread(["NO","KEY","WORKS","ALONE"],636)
d.text((56,760),"2026",font=f,fill=NAVY)
d.text((W/2,760),"SHIFTERS",font=f,fill=NAVY)
img.save('/tmp/press_base.png')
# 손그림 물결
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
c.set_source_rgba(NAVY[0]/255,NAVY[1]/255,NAVY[2]/255,1); c.set_line_width(3.2); c.set_line_cap(cairo.LINE_CAP_ROUND)
x0,y0=W-230,778
c.move_to(x0,y0+12)
c.curve_to(x0+30,y0-14,x0+44,y0-6,x0+50,y0+10); c.curve_to(x0+56,y0+22,x0+64,y0-14,x0+84,y0-6)
c.curve_to(x0+96,y0,x0+98,y0+14,x0+110,y0+4); c.curve_to(x0+130,y0-10,x0+150,y0-6,x0+174,y0-6)
c.stroke()
buf=np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4)[:,:,[2,1,0,3]].copy()
out=img.convert('RGBA'); out.alpha_composite(Image.fromarray(buf,'RGBA'))
out.convert('RGB').save('/home/claude/shifters-site/src-next/image/column/01-press.jpg',quality=88)
Image.open('/home/claude/shifters-site/src-next/image/column/01-press.jpg').resize((800,600)).save('/tmp/press.jpg')
