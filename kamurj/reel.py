import cv2,numpy as np,subprocess,sys,glob,os
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
T='img/'  # 1007x1091 browser screenshots of 1000px product photos
def src(k):
    a=np.array(Image.open(glob.glob(T+f'*{k}.jpg')[0]).convert('RGB'));return a[46:1046,3:1003]
F={}
for fam in('serif','sans'):
  for w in(400,700):
    for sub in('armenian','latin'):
      o=f'fonts/{fam}{w}{sub}.ttf'
      if not os.path.exists(o):
        t=TTFont(glob.glob(f'fonts/d_*/package/files/noto-{fam}-armenian-{sub}-{w}-normal.woff2')[0]);t.flavor=None;t.save(o)
      F[fam,w,sub]=(o,set(TTFont(o).getBestCmap()))
cache={}
def font(ch,fam,w,s):
    for sub in('armenian','latin'):
        o,c=F[fam,w,sub]
        if ord(ch) in c:
            k=(o,s)
            if k not in cache:cache[k]=ImageFont.truetype(o,s)
            return cache[k]
    raise SystemExit('no glyph '+repr(ch))
def text(d,cx,y,s,fam,w,size,col,sp=0):
    W=sum(font(c,fam,w,size).getlength(c)+sp for c in s)-sp
    assert W<=960,(s,W)
    x=cx-W/2
    for c in s:
        f=font(c,fam,w,size);d.text((x,y),c,font=f,fill=col,anchor='ls');x+=f.getlength(c)+sp
BG=(247,241,232);BU=(92,18,32);GO=(168,124,58);DK=(44,26,24)
def prod(k,name,desc,price,eur,i):
    im=Image.new('RGB',(1080,1920),BG);d=ImageDraw.Draw(im)
    text(d,540,300,'ԿԱՄՈՒՐՋ','serif',700,46,BU,10)
    text(d,540,1395,name,'serif',700,64,DK)
    text(d,540,1455,desc,'sans',400,36,(110,86,78))
    text(d,540,1570,price+' դրամ','serif',700,92,BU)
    text(d,540,1632,'Վրաստան՝ '+eur,'sans',400,40,(110,86,78))
    for j in range(5):
        x=540+(j-2)*44;d.ellipse((x-7,1688-7,x+7,1688+7),fill=BU if j==i else (214,199,184))
    return np.array(im),src(k)
P=[('4b62446f','Opera Croque','կլատչ՝ շղթայով','48 300','€123,71'),
('8f7a5593','Paris','ուսապարկ և ուսապայուսակ','55 700','€142,74'),
('987d16d9','Patty Saffiano','ուսապարկ և ուսապայուսակ','56 900','€145,91'),
('dfb8823f','Ribelle','կոմպակտ պայուսակ','64 900','€166,53'),
('1ff9a340','TL Bag','փոքր պայուսակ՝ բռնակով','68 000','€174,46')]
FPS=30;BE=18
def ease(t):t=np.clip(t,0,1);return 1-(1-t)**3
def zoom(img,size,cx,cy,W=1080,H=1920,border=(255,255,255)):
    s=size/1000;M=np.float32([[s,0,cx-size/2],[0,s,cy-size/2]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA if s<.8 else cv2.INTER_LINEAR,borderValue=border)
bg=np.array(BG,np.float32)/255
def pframe(S,n,N):
    base,img=S;t=n/N;e=ease(n/14)
    sz=900+36*t; cx=540+(1-e)*160
    z=zoom(img,sz,cx,840).astype(np.float32)
    out=np.clip(base.astype(np.float32)*z/255,0,255)   # multiply: white photo ground becomes cream
    a=ease(n/10)
    if a<1: out=out*a+np.array(BG,np.float32)*(1-a)
    return out.astype(np.uint8)
def hook():
    im=Image.new('RGB',(1080,1920),BU);d=ImageDraw.Draw(im)
    text(d,540,1290,'Իտալական կաշվե','serif',700,80,(255,250,242))
    text(d,540,1390,'պայուսակներ','serif',700,80,(255,250,242))
    d.line((440,1440,640,1440),fill=(214,174,106),width=3)
    text(d,540,1540,'մինչև 70 000 դրամ','serif',700,84,(232,196,130))
    text(d,540,1605,'5 մոդել · առանց առաքման','sans',400,38,(236,214,204))
    return np.array(im)
HK=hook();MODEL=src('77ebdff8')
def hframe(n,N):
    out=HK.copy();sz=1190+60*n/N
    z=zoom(MODEL,sz,540,600,1080,1180);out[:1180]=z;return out
def end():
    im=Image.new('RGB',(1080,1920),BU);d=ImageDraw.Draw(im);w=(255,250,242);g=(232,196,130)
    text(d,540,620,'ԿԱՄՈՒՐՋ','serif',700,104,g,16)
    text(d,540,690,'Italian Style','serif',400,44,w,4)
    d.line((440,760,640,760),fill=(214,174,106),width=3)
    text(d,540,880,'KAMURJ կոդով՝ 5% զեղչ','serif',700,64,w)
    text(d,540,1000,'Առաքում Հայաստան և Վրաստան','sans',400,46,w)
    text(d,540,1066,'€30 մեկ պատվերի համար','sans',400,46,w)
    d.rounded_rectangle((200,1160,880,1290),65,fill=g)
    text(d,540,1243,'Հղումը՝ պրոֆիլում','serif',700,54,BU)
    text(d,540,1390,'Գները՝ 26.12.2026-ի դրությամբ','sans',400,34,(226,200,190))
    return np.array(im)
EN=end();S=[prod(*p,i) for i,p in enumerate(P)]
scenes=[('h',84)]+[(i,72) for i in range(5)]+[('e',108)]
def fr(k,n,N):
    if k=='h':return hframe(n,N)
    if k=='e':
        a=ease(n/14);return (EN*a+np.array(BU)*(1-a)).astype(np.uint8)
    return pframe(S[k],n,N)
if sys.argv[1]=='test':
    t=[fr(k,N//2,N) for k,N in scenes]
    m=np.hstack([cv2.resize(x,(432,768),interpolation=cv2.INTER_AREA) for x in t]);Image.fromarray(np.vstack([m[:,:1728],np.hstack([m[:,1728:],np.zeros((768,432,3),np.uint8)])])).save('sheet.png')
else:
    pr=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i music.wav -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart reel.tmp.mp4'.split(),stdin=subprocess.PIPE)
    for k,N in scenes:
        for n in range(N):pr.stdin.write(fr(k,n,N).tobytes())
    pr.stdin.close();assert pr.wait()==0;os.rename('reel.tmp.mp4','reel.mp4')
