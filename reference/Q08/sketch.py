"""埃皮达鲁斯下层看台。每两级窄阶升高一排长座，行人的脚落在踏面上。"""
from pencil import *

rows=34
aisles=np.linspace(-1.51,1.51,8)

def point(angle,row):
    # 近席的投影间距随距离增大；同一条射线上的级数可直接换算成落脚点。
    radius=213+8.2*row+.43*row**2
    height=67+3.8*row+.158*row**2
    return 565+radius*sin(angle),197+height*cos(angle)

def landscape(p):
    p.line([(0,79),(79,54),(140,73),(207,55),(285,64),(370,28),(431,41),
            (524,76),(618,56),(694,67),(780,42),(862,56),(960,36)],leaf,1.4)
    for j in range(2 if p.detail==1 else 4):
        a=88+12*j
        pts=[(x,a+7*sin(x*.016+j*1.7)+4*sin(x*.067+2*j)) for x in range(0,970,6)]
        if j in (1,3) and p.detail>=2:
            pts=[(x,y-2.4*abs(sin(.63*x+j))) for x,y in pts]
        p.line(pts,leaf if j==3 else light,.7+j*.16)
    if p.detail>=3:
        rng=np.random.default_rng(19)
        for j in range(64):
            x=rng.uniform(0,960)
            y=104+6*sin(x*.016)+rng.uniform(-8,8)
            p.line(bez((x,y),(x+2,y-4),(x+4,y-3),(x+7,y-1)),leaf,.65)
    for x,y,w in [(175,148,97),(277,143,64),(350,151,54),(444,145,92),(634,141,83),(745,148,70)]:
        p.poly([(x,y),(x+4,y-8),(x+w,y-10),(x+w-2,y),(x+2,y+4)],paper,mid,1)
        if p.detail>=3:
            for k in range(13,w-3,16):
                p.line([(x+k,y-8),(x+k-1,y)],light,.7)

def orchestra(p):
    p.oval(565,197,202,61,paper,gold,1.5)
    p.oval(565,197,6,1.9,None,mid,1)
    if p.detail>=2:
        p.line(arc(565,197,207,64,3,177),mid,1.1)
        for j in range(18):
            t=.3*j
            p.dot(565+150*cos(t),198+34*sin(t*3.7),gold,.65)

def seating(p):
    narrow=.014
    local=not p.on(2,2)
    for j in range(2 if local else rows):
        if p.detail==1 and j%4:
            continue
        for i,(a,b) in enumerate(zip(aisles,aisles[1:])):
            lo,hi=a+narrow,b-narrow
            ts=np.linspace(lo,hi,24)
            p.line([point(t,j) for t in ts],mid,1)
            if p.detail>=2:
                p.line([point(t,j+.30) for t in ts],gold,.65)
                for t in (lo,hi):
                    p.line([point(t,j),point(t,j+1)],mid,1)
            if p.detail>=3:
                count=4 if j>15 else 3
                for k in range(count):
                    phase=((k+.33+((j*3+i)%5)*.12)/count)
                    t=lo+(hi-lo)*phase
                    p.line([point(t,j+.32),point(t+.001,j+.68),point(t+.002,j+.99)],light,.75)
                if (j+2*i)%5==0:
                    t=lo+.063
                    p.line([point(t,j+.02),point(t+.008,j+.13),point(t+.013,j+.02)],gold,.8)
        if p.detail>=2:
            for t in aisles:
                for step in (j,j+.5):
                    p.line([point(t-narrow,step),point(t+narrow,step)],mid,.85)
    if not local:
        for r in (rows,rows+.72):
            p.line([point(t,r) for t in np.linspace(aisles[0],aisles[-1],140)],mid,1.5)

def descending(p,edit):
    t=aisles[2]
    j=28-1.5*edit
    x,y=point(t,j)
    h=22+2.6*j
    foot_a=point(t-.006,j)
    foot_b=point(t+.006,j-.5)
    for sign,foot in ((-1,foot_a),(1,foot_b)):
        p.path([(x+sign*h*.05,y-h*.43),(foot[0]+4,y-h*.23),foot,
                (foot[0]+5,foot[1]-2)],h*.071,paper,mid,1.3)
    p.poly([(x-8,y-h*.43),(x-10,y-h*.77),(x-4,y-h*.82),
            (x+6,y-h*.82),(x+11,y-h*.75),(x+8,y-h*.44)],paper,red,1.7)
    p.oval(x+2,y-h*.90,h*.067,h*.09,paper,gold,1.4)
    p.path([(x-8,y-h*.75),(x-14,y-h*.57),(x-17,y-h*.49)],4,paper,red,1.2)
    p.path([(x+9,y-h*.74),(x+15,y-h*.62),(x+18,y-h*.67)],4,paper,red,1.2)
    if p.detail>=3:
        p.line(bez((x-6,y-h*.72),(x-11,y-h*.59),(x+7,y-h*.55),(x+7,y-h*.71)),gold,1)
        p.line([(x-6,y-h*.58),(x+6,y-h*.57)],mid,.8)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,3)
    if p.on(1,3):
        landscape(p)
    if p.on(1,1):
        orchestra(p)
    if p.on(2,1):
        seating(p)
    if p.on(3,3):
        walker(p,705,152,22,0,paper,mid)
        descending(p,edit)
    return p.finish()

if __name__=='__main__':
    save(draw)
