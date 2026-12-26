"""流水筒车。轮周构件用同一极角，筒口坐标决定倾水起点，槽、轴和木桩独立。"""
from pencil import *

wood,rope,bamboo,wet,bank='#947044','#795646','#a57e36','#548596','#688263'
cx,cy,radius=359,296,216
count=14

def wheel_point(angle,r,depth=0):
    return cx+.87*r*cos(angle)+depth,cy+r*sin(angle)-.34*depth

def timber(p,a,b,w):
    dx,dy=b[0]-a[0],b[1]-a[1]; length=hypot(dx,dy)
    ux,uy=-dy/length*w/2,dx/length*w/2
    def point(t,s):
        x,y=mix(a,b,t)
        return x+s*ux,y+s*uy
    p.poly([point(0,-1),point(1,-1),point(1,1),point(0,1)],paper,wood,1.45)
    if p.detail>=3: p.line([point(.03,.4),point(.94,.47)],wood,.82)

def stand(p,depth,front):
    x,y=wheel_point(0,0,depth)
    for s in (-1,1):
        foot=(x+s*(42 if front else 29),y+221-s*5)
        timber(p,foot,(x+s*8,y-2),15)
        if p.detail>=3:
            for j in range(2):
                t=.65+.022*j; a,b=mix(foot,(x+s*8,y-2),t)
                p.line([(a-7,b-2),(a+7,b+2)],rope,.9)
    p.poly([(x-18,y+12),(x-20,y-14),(x-11,y-16),(x-8,y-2),(x+7,y+1),
            (x+11,y-14),(x+18,y-12),(x+16,y+15)],paper,wood,1.5)

def spoked_wheel(p,angles):
    for depth in (43,0):
        for r in (radius-26,radius-18):
            p.line([wheel_point(t,r,depth) for t in np.linspace(0,2*pi,181)],wood,1.7)
        for a in angles:
            p.line([wheel_point(a-.13,20,depth),wheel_point(a,radius-20,depth)],wood,1.35)
            if p.detail>=2:
                p.line([wheel_point(a+.16,20,depth),wheel_point(a-.085,radius-22,depth)],bamboo,.9)
    for a in angles:
        p.poly([wheel_point(a-.045,181),wheel_point(a+.018,224),
                wheel_point(a+.018,224,41),wheel_point(a-.045,181,41)],paper,wood,1.25)
        if p.detail>=3:
            p.line([wheel_point(a-.012,200,3),wheel_point(a-.012,200,37)],wood,.82)
    for depth in (40,0):
        p.oval(*wheel_point(0,0,depth),19,21,paper,wood,1.45)
    p.line([wheel_point(-pi/2,21),wheel_point(-pi/2,21,40)],wood,1.1)

def bucket(p,a):
    # 每一筒绕自己的轴构造竹节、绑绳和椭圆口沿。
    x,y=wheel_point(a,radius-3)
    dx,dy=.87*(sin(a)-.28*cos(a)),-cos(a)-.28*sin(a)
    length=hypot(dx,dy); dx/=length;dy/=length
    def at(t,s): return x+t*dx-s*dy,y+t*dy+s*dx
    def ring(t,w=7):
        return [at(t+2.8*cos(v),w*sin(v)) for v in np.linspace(0,2*pi,37)]
    p.poly([at(-26,-6.4),at(30,-7.8),at(30,7.8),at(-26,6.4)],paper,bamboo,1.45)
    p.line(ring(30,7.8),ink,1.2)
    if p.detail>=2:
        p.line([at(-23,-2),at(26,-3)],bamboo,.9)
        p.line(ring(-19,6.6),bamboo,.85)
    if p.detail>=4:
        for t in (-10,-6,13,17):
            p.line([at(t-1,-7),at(t+2,7)],rope,1.05)
        p.line([at(-9,-7),at(-2,-13),at(6,-14)],rope,.9)
        p.line([at(14,7),at(10,13),at(5,13)],rope,.9)
        p.line([at(30+1.8*cos(v),5.6*sin(v)) for v in np.linspace(.2,pi,17)],bamboo,.8)
    return at(30,3)

def trough(p,long):
    # 唇边缓落，远端接入田渠。槽内的水线固定在内侧。
    end=887 if long else 435
    def lip(x): return 145+(x-242)*.081
    p.poly([(242,lip(242)),(263,lip(242)-15),(end+23,lip(end)-15),(end,lip(end))],paper,wood,1.4)
    p.poly([(242,lip(242)),(end,lip(end)),(end,lip(end)+13),(242,lip(242)+13)],paper,wood,1.5)
    p.line([(265,lip(242)-11),(end+19,lip(end)-11)],wood,1)
    if p.detail>=3:
        for x in range(279,end-16,83):
            p.dot(x,lip(x)+7,rope,1.15)
    if long and p.on(5,5):
        p.line([(279,lip(279)-7),(end+10,lip(end)-6),(end+11,247)],wet,1.3)
        if p.detail>=5:
            p.line(bez((end+11,248),(895,253),(873,256),(865,266)),wet,1.15)
            p.line(bez((865,266),(848,274),(886,277),(943,280)),wet,1)
    return lip

def landscape(p,far):
    if far:
        p.poly([(539,321),(745,242),(898,229),(963,227),(966,438),(710,379)],paper,bank,1.5)
        for j in range(3):
            p.line(bez((724,311+j*27),(811,278+j*29),(885,299+j*30),(962,294+j*37)),bank,1)
        for j in range(22):
            x=755+((j*67)%199);y=275+((j*19)%72)
            p.line([(x-3,y-7),(x,y),(x+3,y-9)],bank,.95)
    for j in range(42 if p.detail>=3 else 16):
        x=(j*137+14)%937;y=363+(j*47)%206
        p.line(bez((x,y),(x+8,y-2),(x+24,y+1)),light,.85)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,5)
    phase=-pi/2+.09-(pi/count if edit else 0)
    angles=[phase-i*2*pi/count for i in range(count)]
    if p.on(1,4): landscape(p,p.on(1,5))
    if p.on(4,5):
        for x in (685,850):
            y=145+(x-242)*.081
            timber(p,(x+3,329),(x,y+7),13)
            timber(p,(x+2,251),(x+30,y+9),8)
    if p.on(2,3): stand(p,75,False)
    if p.on(3,2):
        spoked_wheel(p,angles)
        for a in angles[1:]: bucket(p,a)
    if p.on(2,3):
        timber(p,wheel_point(0,0,-47),wheel_point(0,0,90),20)
        stand(p,-44,True)
        p.oval(*wheel_point(0,0,-48),8,10,paper,mid,1.3)
    if p.on(4,1): lip=trough(p,p.on(4,5))
    if p.on(3,1):
        x,y=bucket(p,angles[0])
        if p.on(5,1):
            end=x-19; h=lip(end)-6
            for j in range(3 if p.detail>=5 else 1):
                p.line(bez((x+j*1.6,y),(x-12+j*2,y+5),(end+j*2,h-24),(end+j*1.3,h)),wet,1.05)
            if p.detail>=5:
                p.line(arc(end,h,9,2,7,340),wet,.85)
                for u,v in ((-7,-4),(5,-3),(11,-1)): p.dot(end+u,h+v,wet,.95)
    if p.on(5,4):
        for x in (43,122,209,314,417):
            p.line(bez((x,503),(x+13,504),(x+25,496),(x+51,499)),wet,1.1)
        p.line(bez((270,514),(302,507),(346,527),(388,516)),wet,1.25)
    return p.finish()

if __name__=='__main__':
    save(draw)
