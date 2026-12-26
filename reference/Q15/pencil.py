"""白纸线稿。坐标原点在左上，单位为设计像素。"""
from pathlib import Path
from math import pi, sin, cos, radians, atan2, hypot
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ink, mid, light, pale = '#263e50', '#526c78', '#829da7', '#aabdc1'
red, rose, gold, tan = '#a85440', '#bc7a69', '#a77535', '#b29b79'
sea, sky, leaf, paper = '#568795', '#9dbfc9', '#708572', '#ffffff'


def mix(a,b,t=.5):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def arc(x,y,w,h,a=0,b=360,n=48):
    return [(x+w*cos(t),y+h*sin(t)) for t in np.linspace(radians(a),radians(b),n+1)]


def bez(*pts,n=28):
    points=np.asarray(pts,float)
    t=np.linspace(0,1,n+1)[:,None,None]
    for _ in range(len(pts)-1):
        points=(1-t)*points[...,:-1,:]+t*points[...,1:,:]
    return [tuple(q) for q in points[:,0]]


class Sheet:
    def __init__(self,strategy,round_no,rounds,portrait=False):
        self.w,self.h=(600,960) if portrait else (960,600)
        self.s=(strategy or 'B').upper()
        self.r=rounds if round_no is None else int(round_no)
        if self.s not in ('B','C','D') or self.r not in range(1,rounds+1):
            raise ValueError(f'策略应为 B/C/D，轮次应为 1 至 {rounds}')
        self.detail=self.r if self.s=='B' else rounds
        self.k=3
        self.im=Image.new('RGB',(self.w*self.k,self.h*self.k),paper)
        self.pen=ImageDraw.Draw(self.im)

    def on(self,c,d,b=1):
        return self.r >= {'B':b,'C':c,'D':d}[self.s]

    def xy(self,pts):
        return [(round(x*self.k),round(y*self.k)) for x,y in pts]

    def width(self,w):
        return round(self.k*min(2.2,max(1.2,w)))

    def line(self,pts,c=ink,w=1.8):
        coords=self.xy(pts)
        if c and len(coords)>1:
            self.pen.line(coords,fill=c,width=self.width(w),joint='curve')

    def poly(self,pts,f=paper,c=ink,w=1.8):
        pts=list(pts)
        if len(pts)<3:
            return
        if f:
            self.pen.polygon(self.xy(pts),fill=paper)
        if c:
            self.line(pts+[pts[0]],c,w)

    def box(self,x,y,u,v,f=paper,c=ink,w=1.8):
        self.poly([(x,y),(u,y),(u,v),(x,v)],f,c,w)

    def oval(self,x,y,a,b=None,f=paper,c=ink,w=1.8):
        b=a if b is None else b
        self.pen.ellipse(self.xy([(x-a,y-b),(x+a,y+b)]),fill=paper if f else None,
                         outline=c,width=self.width(w))

    def dot(self,x,y,c=ink,r=1.2):
        r=min(2.2,max(.35,r))
        self.pen.ellipse(self.xy([(x-r,y-r),(x+r,y+r)]),fill=c)

    def path(self,pts,w=10,f=paper,c=ink,edge=1.6):
        """按中心线放样管状轮廓。白纸遮住位于构件后面的线。"""
        chain=[]
        for pt in pts:
            pt=tuple(pt)
            if not chain or hypot(pt[0]-chain[-1][0],pt[1]-chain[-1][1])>.01:
                chain.append(pt)
        if len(chain)<2:
            return
        if w<=3:
            self.line(chain,c or f,edge)
            return
        half=w/2
        normals=[]
        for (x,y),(u,v) in zip(chain,chain[1:]):
            length=hypot(u-x,v-y)
            normals.append(((y-v)/length,(u-x)/length))
        left,right=[],[]
        for i,(x,y) in enumerate(chain):
            a=normals[max(0,i-1)]
            b=normals[min(i,len(normals)-1)]
            factor=half/max(.45,1+a[0]*b[0]+a[1]*b[1])
            dx,dy=(a[0]+b[0])*factor,(a[1]+b[1])*factor
            left.append((x+dx,y+dy))
            right.append((x-dx,y-dy))
        self.poly(left+right[::-1],f,c,edge)

    def ripple(self,x,y,w,h,count,seed=11,c=light):
        rng=np.random.default_rng(seed)
        for u,v,t in rng.uniform(0,1,(count,3)):
            a,b=x+u*w,y+v*h
            self.line([(a,b),(a+3+8*t,b+.5),(a+6+15*t,b-.3)],c,1.2)

    def finish(self):
        return self.im.resize((self.w*3//2,self.h*3//2),Image.Resampling.LANCZOS)


def walker(p,x,y,h,step=1,coat=rose,c=red,hat=False,arm=None):
    """人物以脚底定位。步幅的正负号决定朝向。"""
    k=h/100
    def pt(a,b):
        return x+a*k*(1 if step>=0 else -1),y-b*k
    for sign in (-1,1):
        stride=abs(step)*sign
        p.path([pt(sign*4,45),pt(7*stride+3,24),pt(16*stride,4),pt(16*stride+6,2)],6*k,paper,c,1.3)
    p.poly([pt(-10,44),pt(-9,75),pt(-4,81),pt(5,82),pt(12,76),pt(9,43)],coat,c,1.5)
    p.oval(*pt(1,91),7*k,9*k,paper,c,1.4)
    p.line([pt(5,92),pt(9,88),pt(6,87)],c,1.2)
    if hat:
        p.line([pt(-10,94),pt(13,94)],gold,1.6)
    p.path([pt(-4,75),pt(-5,61),arm or pt(6-10*abs(step),49)],4.5*k,coat,c,1.3)


def tree(p,x,y,h,c=leaf):
    p.line([(x,y),(x-h*.015,y-.55*h),(x,y-h)],c,1.3)
    for level in (.24,.40,.57,.72):
        width=h*(1-level)*.28
        for side in (-1,1):
            p.line([(x,y-h*level),(x+side*width*.55,y-h*(level+.05)),
                    (x+side*width,y-h*(level+.15))],c,1.2)


def save(draw):
    import sys
    draw().save(Path(sys.argv[0]).with_name('sketch.png'))
