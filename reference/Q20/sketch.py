"""IGB-40 木架打桩机。机架坐标固定；重锤、夹爪和下垂绳段共用起升高度。"""
from pencil import *

wood,grain,iron,cord='#946b43','#ab875b','#485e68','#976449'
axis=213
crown=(233,81)
winch=(360,728)

def beam(p,a,b,width):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy); u,v=-.5*width*dy/length,.5*width*dx/length
    def at(t,s):
        x,y=mix(a,b,t); return x+s*u,y+s*v
    p.poly([at(0,-1),at(1,-1),at(1,1),at(0,1)],paper,wood,1.55)
    p.line([at(.005,.54),at(.995,.54)],grain,.9)
    if p.detail>=4:
        for t in (.24,.71):
            p.line(bez(at(t,-.42),at(t+.035,-.57),at(t+.081,-.23),at(t+.12,-.36)),grain,.75)
        for t in (.036,.965): p.dot(*at(t,-.04),iron,1)

def base(p):
    for a,b in (((104,866),(381,783)),((241,902),(518,818)),
                ((381,783),(518,818)),((104,866),(241,902))):
        beam(p,a,b,15)
    p.line([(75,875),(241,924),(546,832)],light,1)
    if p.detail>=3:
        for x,y in ((144,883),(249,911),(497,838)):
            p.line([(x,y),(x+13,y-2)],light,.8)

def frame(p):
    for a,b in (((163,80),(145,866)),((270,85),(252,895))):
        beam(p,a,b,17)
    beam(p,(155,81),(277,86),17)
    for y in (181,314):
        beam(p,(159,y),(266,y+3),8)
    if p.detail>=2:
        for x,y in ((145,859),(250,888)):
            p.poly([(x-10,y-3),(x+10,y+1),(x+10,y+12),(x-10,y+9)],paper,iron,1.1)

def pile(p):
    p.poly([(axis-10,624),(axis+11,626),(axis+10,858),(axis+4,886),
            (axis-5,888),(axis-11,859)],paper,wood,1.5)
    p.oval(axis,625,11,3,paper,wood,1.15)
    for y in (679,748):
        p.line(bez((axis-13,y-4),(axis-6,y-8),(axis+10,y-7),(axis+14,y-3)),iron,1.25)
        p.poly([(axis-15,y-3),(axis-6,y),(axis+14,y-2),(axis+14,y+3),
                (axis-4,y+5),(axis-15,y+1)],paper,iron,1.25)
        beam(p,(153,y-4),(axis-14,y-2),6)
        if p.detail>=2: p.dot(axis+8,y+1,iron,1)
    if p.detail>=4:
        p.line(bez((axis-5,765),(axis+3,784),(axis-8,828),(axis-4,847)),grain,.9)

def raised_hammer(p,y):
    def at(dx,dy): return axis+dx,y+dy
    p.poly([at(-18,0),at(14,0),at(24,15),at(24,125),
            at(16,151),at(7,160),at(-8,160),at(-22,132),at(-26,20)],paper,wood,1.7)
    p.line([at(14,2),at(17,18),at(17,125),at(8,149)],grain,1.05)
    for h in (15,118):
        p.poly([at(-27,h),at(0,h+4),at(26,h+1),at(26,h+10),at(0,h+13),at(-27,h+8)],paper,iron,1.4)
        if p.detail>=3:
            for dx in (-16,12): p.dot(*at(dx,h+6),iron,1)
    p.oval(*at(0,-3),9,7,paper,iron,1.35)
    # 两爪在吊耳下缘内扣，以交叉拉杆绕销轴开合。
    for s in (-1,1):
        p.poly([at(-9*s,-53),at(1*s,-34),at(18*s,-11),at(16*s,-3),
                at(6*s,1),at(4*s,-3),at(11*s,-7),at(11*s,-12),
                at(-3*s,-33),at(-13*s,-49)],paper,iron,1.15)
    p.oval(*at(0,-33),5,4.8,paper,iron,1.3)
    p.oval(*at(0,-58),7,8,None,iron,1.4)
    if p.detail>=4:
        p.dot(*at(0,-33),iron,1.1)
        for dx in (-14,-5,6):
            p.line(bez(at(dx,34),at(dx+5,58),at(dx-5,78),at(dx+1,98)),grain,.85)
        for dx in (-13,13):
            p.line([at(dx,-12),at(dx*.79,-8)],light,.8)

def head_sheave(p):
    x,y=crown
    for u in (-3,0):
        p.oval(x+u,y+u*.25,20,21,paper,wood,1.5)
    if p.detail>=3:
        p.line(arc(x,y,15,16,167,365),grain,1)
        p.oval(x,y,4,4,paper,iron,1.1)

def windlass(p):
    x,y=winch
    beam(p,(253,754),(395,715),12)
    # 卷筒置于手轮后，棘爪从轴承座上方咬入齿槽。
    p.poly([(x-75,y-14),(x-4,y-34),(x+3,y-9),(x-67,y+12)],paper,wood,1.35)
    p.oval(x-68,y-1,8,14,None,wood,1.3)
    if p.detail>=3:
        for i in range(9):
            a=x-62+i*4; b=y-3-i*1.05
            p.line(bez((a-4,b-10),(a+3,b-4),(a+4,b+6),(a+3,b+11)),cord,.85)
        teeth=[]
        for j in range(12):
            t=j*pi/6
            for offset,r in ((0,17),(.13,21),(.31,18)):
                teeth.append((x-20+.64*r*cos(t+offset),y-2+r*sin(t+offset)))
        p.poly(teeth,paper,iron,1)
        p.poly([(x-41,y-30),(x-36,y-32),(x-27,y-26),(x-21,y-20),
                (x-24,y-15),(x-30,y-19)],paper,iron,1.1)
        p.dot(x-37,y-28,iron,1.05)
    for j in range(6):
        t=j*pi/3+.27
        beam(p,(x+4*cos(t),y+5*sin(t)),(x+39*cos(t),y+48*sin(t)),4.7)
    p.oval(x,y,9,10,paper,wood,1.2)
    p.oval(x,y,3,4,None,iron,1)
    if p.detail>=4:
        p.line([(x+37,y+12),(x+45,y+10),(x+46,y+14),(x+38,y+16)],iron,.9)

def rope_path(p,y):
    x,z=crown
    p.line([(axis,y-66),(axis,z)]+arc(x,z,20,21,180,351)+[(309,winch[1]-16)],cord,1.5)
    if p.detail>=4:
        p.line(arc(x,z,17.8,18.8,196,312),cord,.75)
        for i in range(6):
            t=(i+1)/8
            a,b=mix((axis,z+9),(axis,y-67),t)
            p.line([(a-1,b-1),(a+1,b+2)],cord,.75)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4,True)
    y=432 if edit else 209
    if p.on(1,4): base(p)
    if p.on(2,4):
        for a,b in (((166,84),(330,804)),((271,88),(407,834)),
                    ((149,756),(324,709)),((253,760),(393,720))):
            beam(p,a,b,14)
    if p.on(2,2):
        frame(p); pile(p)
    if p.on(3,3):
        head_sheave(p); windlass(p)
        if p.on(4,3): rope_path(p,y)
    if p.on(4,1): raised_hammer(p,y)
    return p.finish()

if __name__=='__main__':
    save(draw)
