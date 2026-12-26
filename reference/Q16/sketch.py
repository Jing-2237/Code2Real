"""刘翔跨末栏。左腿攻栏、右膝外展，触地时双臂和骨盆一起换相位。"""
from pencil import *

track,cyan,kit,ochre='#a36d60','#65909a','#ac4341','#9a7548'
bar_y=351

def sweep(p,stations,color):
    """从肩、肘、腕或髋、膝、踝的截面描出肢体两条边。"""
    left,right=[],[]
    for i,(point,r) in enumerate(stations):
        before=stations[max(0,i-1)][0]; after=stations[min(len(stations)-1,i+1)][0]
        dx,dy=after[0]-before[0],after[1]-before[1]
        d=hypot(dx,dy)
        u,v=-dy*r/d,dx*r/d
        left.append((point[0]+u,point[1]+v)); right.append((point[0]-u,point[1]-v))
    p.poly(left+right[::-1],paper,color,1.65)

def spike(p,ankle,toe):
    ax,ay=ankle; tx,ty=toe
    dx,dy=tx-ax,ty-ay
    def at(t,h): return ax+t*dx,ay+t*dy+h
    p.poly([at(-.15,-3),at(0,-10),at(.23,-8),at(.48,-3),at(.9,-2),
            at(1.07,2),at(1.04,5),at(.67,8),at(-.1,7)],paper,kit,1.6)
    if p.detail>=3:
        p.line([at(.04,3),at(.56,6),at(.98,4)],ochre,.9)
    if p.detail>=4:
        for t in (.41,.57,.74,.9):
            p.line([at(t,7),at(t+.035,11),at(t+.065,7)],ink,.85)
        for t in (.26,.36,.46):
            p.line([at(t,-6),at(t+.1,-2)],mid,1)

def limb(p,hip,knee,ankle,toe):
    thigh=mix(hip,knee,.44)
    calf=mix(knee,ankle,.35)
    sweep(p,[(hip,17),(thigh,16),(mix(hip,knee,.83),11),(knee,11),
             (mix(knee,ankle,.15),10),(calf,12),(mix(knee,ankle,.7),8),(ankle,5)],ochre)
    sweep(p,[(hip,19),(mix(hip,knee,.34),19),(thigh,17)],kit)
    if p.detail>=2:
        x,y=knee
        p.line(bez((x-5,y-5),(x+5,y-1),(x+5,y+4)),mid,.95)
        p.line(bez(mix(hip,knee,.57),mix(hip,knee,.72),mix(hip,knee,.82)),ochre,.9)
    spike(p,ankle,toe)

def arm(p,shoulder,elbow,hand):
    sweep(p,[(shoulder,11),(mix(shoulder,elbow,.47),11),(elbow,7),
             (mix(elbow,hand,.26),8),(mix(elbow,hand,.82),4.5),(hand,6)],ochre)
    x,y=hand
    p.line(bez((x-4,y-2),(x,y-6),(x+7,y-3),(x+5,y+3)),ochre,1.2)
    if p.detail>=3: p.line([(x-1,y),(x+4,y-1)],mid,.8)

def athlete(p,land):
    if land:
        hip=(552,320); neck=(565,201)
        left=((575,326),(602,435),(612,539),(642,548))
        right=((535,324),(449,374),(424,295),(398,282))
        back=((593,223),(649,254),(665,181))
        front=((541,223),(480,278),(437,316))
    else:
        hip=(452,234); neck=(505,121)
        left=((465,236),(573,229),(679,277),(719,271))
        right=((437,240),(333,244),(374,309),(343,322))
        back=((521,145),(591,167),(631,133))
        front=((478,142),(514,212),(586,233))
    limb(p,*right)
    if p.on(4,2): arm(p,*back)
    limb(p,*left)
    if not p.on(4,2): return
    hx,hy=hip; nx,ny=neck
    p.poly(bez((nx-13,ny-4),(nx-16,ny+10),(nx-31,ny+11),(nx-35,ny+30))+
           [(hx-21,hy-21),(hx-28,hy+8),(hx+24,hy+14),(hx+32,hy-9),
            (nx+28,ny+40),(nx+28,ny+24),(nx+13,ny+12),(nx+13,ny-7)],paper,kit,1.9)
    if p.detail>=2:
        p.line(bez((nx-19,ny+12),(nx-5,ny+36),(nx+13,ny+15)),kit,1.5)
        p.line(bez((nx+21,ny+16),(nx+17,ny+31),(nx+26,ny+43)),ochre,1)
        p.line([(hx-19,hy-6),(hx+28,hy+1)],kit,1.2)
    if p.detail>=3:
        bx,by=mix(neck,hip,.48)
        p.poly([(bx-13,by-5),(bx+19,by-3),(bx+14,by+17),(bx-19,by+14)],paper,mid,.95)
        for i in range(3):
            p.line([(bx-11+7*i,by+1),(bx-8+7*i,by+2),(bx-10+7*i,by+9)],mid,.8)
    arm(p,*front)
    x,y=nx,ny-22
    p.poly(bez((x-25,y-8),(x-27,y-34),(x-4,y-45),(x+15,y-32))+
           [(x+23,y-23),(x+24,y-12),(x+29,y-2),(x+24,y+2),(x+23,y+13),
            (x+12,y+22),(x+1,y+23),(x-12,y+13),(x-17,y+2),(x-22,y+1)],paper,ink,1.6)
    p.line(bez((x-24,y-3),(x-13,y-1),(x-9,y-20),(x-3,y-22))+
           [(x+2,y-18),(x+4,y-22),(x+9,y-19),(x+12,y-24),(x+20,y-20)],ink,1.55)
    if p.detail>=3:
        p.line([(x+3,y-7),(x+12,y-9),(x+16,y-7)],ink,1.2)
        p.dot(x+12,y-5,ink,1.1)
        p.line([(x+19,y-1),(x+22,y+3),(x+17,y+4)],mid,.9)
        p.line(bez((x+8,y+12),(x+14,y+9),(x+19,y+11)),mid,.9)
        p.line(arc(x-12,y-1,3,6,115,365),mid,.85)

def hurdle(p,x,feet):
    for s in (-1,1):
        u=x+s*165
        if feet:
            p.poly([(u-4,bar_y+11),(u+4,bar_y+11),(u+5,497),(u-5,498)],paper,mid)
            p.poly([(u-6,495),(u+4,493),(u+51,516),(u+41,519)],paper,mid)
            if p.detail>=2: p.dot(u,443,cyan,1.2)
    p.box(x-178,bar_y,x+178,bar_y+13,paper,ink,1.7)
    if p.detail>=2:
        for u in range(x-161,x+153,74):
            p.line([(u,bar_y+1),(u,bar_y+12)],cyan,1.25)
            p.line([(u+34,bar_y+1),(u+34,bar_y+12)],cyan,1.25)
    if p.detail>=4:
        for u in (x-166,x+166):
            p.dot(u,bar_y+6,ink,1.35)

def stands(p):
    for y in (74,130,183,242):
        p.line([(0,y+13),(470,y),(960,y+2)],light,1)
    for x in range(17,960,63):
        p.line([(x-6,44),(x+11,43)],light,1.2)
        if p.detail>=3:
            for j in range(3): p.dot(x+j*5,45,ochre,1.2)

def edge_runner(p,x,s,y):
    def pt(u,v): return (x+s*u,y+v)
    sweep(p,[(pt(1,0),18),(pt(11,53),21),(pt(-6,96),16)],cyan)
    sweep(p,[(pt(-6,93),12),(pt(51,121),10),(pt(23,169),5)],mid)
    sweep(p,[(pt(0,8),8),(pt(39,48),6),(pt(72,24),4)],mid)
    p.oval(*pt(3,-21),17,23,paper,mid,1.3)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    if p.on(1,4): stands(p)
    if p.on(1,3):
        for u in (-470,198,756,1340):
            p.line([mix((475,245),(u,601),.15),(u,601)],track,1.3)
    if p.on(2,3):
        for x in (36,924): hurdle(p,x,True)
    if p.on(3,4):
        edge_runner(p,-3,1,188)
        edge_runner(p,952,-1,226)
    if p.on(2,1): hurdle(p,482,p.on(2,3))
    if p.on(4,1): athlete(p,edit)
    return p.finish()

if __name__=='__main__':
    save(draw)
