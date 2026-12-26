"""抛秧与插秧。用泥根和绑草区分一捆秧把、手中小撮与田中已插的苗。"""
from pencil import *

grass,root,soil,cloth,skin='#527957','#986a3d','#9c7655','#56798b','#966651'

def rice(p,x,y,h,angle,count,roots=False,tied=False):
    def at(u,v): return x+h*(u*cos(angle)-v*sin(angle)),y+h*(u*sin(angle)+v*cos(angle))
    number=count if p.detail>=3 else min(count,7)
    for j in range(number):
        t=(j+.5)/number-.5
        length=.72+.23*cos(j*2.63)
        p.line(bez(at(.12*t,.025),at(.21*t,-.32),at(.66*t,-.75),at(t*1.05,-length)),grass,1.15)
        if roots and p.detail>=3:
            tip=.20+.10*sin(2*j)
            p.line(bez(at(.13*t,.008),at(.13*t,.12),at(.31*t+.02*sin(j),tip)),root,.85)
            if j%2==0:
                p.line([at(.22*t,.125),at(.35*t+.018,.19)],root,.7)
    if tied:
        for v in (-.12,-.08):
            p.line(bez(at(-.1,v),at(0,v+.02),at(.10,v-.02)),soil,1.5)
        p.line([at(.084,-.11),at(.18,-.04),at(.22,-.07)],soil,1)

def willow(p,x,y,h):
    p.line(bez((x,y),(x+8,y-h*.46),(x-7,y-h*.71),(x+6,y-h)),soil,1.6)
    for j in range(7):
        s=1 if j%2 else -1
        u=x+s*h*(.17+.035*j); v=y-h*(.65+.05*(j%3))
        p.line(bez((x+3,y-h*.54),(u,y-h*1.14),(u+s*8,v)),grass,1.2)
        if p.detail>=2:
            p.line(bez((u-4*s,v-17),(u+5*s,v-1),(u+2*s,v+14)),grass,.85)

def distance(p):
    for x,h in ((28,95),(64,69),(320,75),(352,103),(918,62)):
        willow(p,x,263,h)
    p.poly(bez((73,267),(151,195),(224,188),(302,260))+
           [(282,265)]+bez((282,265),(233,220),(164,197),(100,269)),paper,mid,1.4)
    p.line(bez((76,255),(170,179),(227,184),(302,249)),soil,1.1)
    for t in np.linspace(.1,.94,10):
        q=bez((76,255),(170,179),(227,184),(302,249),n=100)[int(100*t)]
        p.line([(q[0],q[1]),(q[0],q[1]+8)],soil,.8)
    p.line([(0,271),(157,269),(299,265),(457,268),(634,264),(959,260)],grass,1)

def field(p):
    for dest in (-135,55,260,486,718,941):
        for t in np.linspace(.13,.98,9)**1.55:
            x,y=mix((250,274),(dest,638),t)
            rice(p,x,y,7+33*t,-.05,4)
    if p.detail>=3:
        for j in range(41):
            x=(41+j*137)%924;y=295+((j*61)%273)
            p.line(bez((x,y),(x+6,y-1.3),(x+18+j%7,y+.6)),light,.9)

def bank(p):
    p.poly([(652,275),(960,250),(960,416),(784,363),(711,324)],paper,grass,1.7)
    p.line(bez((653,278),(726,357),(824,392),(961,430)),soil,1.2)
    if p.detail>=2:
        for x in range(800,950,19):
            y=341+(x-800)*.32
            p.line([(x-4,y-8),(x,y),(x+4,y-11)],grass,1)

def farmer(p,hip,neck,knees,feet,elbows,hands,look,size=1):
    hx,hy=hip; nx,ny=neck
    # 农衣的衣襟、袖口、裤脚都随弯腰或投掷方向倾斜。
    for i,(knee,foot) in enumerate(zip(knees,feet)):
        offset=(-1 if i==0 else 1)*7*size
        a=(hx+offset,hy)
        cuff=mix(knee,foot,.36)
        p.path([a,knee,cuff],17*size,paper,cloth,1.25)
        p.path([cuff,foot],9*size,paper,skin,1.1)
        p.line([foot,(foot[0]+look*11*size,foot[1]+1)],soil,1.5)
    dx,dy=nx-hx,ny-hy; d=hypot(dx,dy)
    u,v=-dy/d*size,dx/d*size
    def at(t,w):
        x,y=mix(hip,neck,t)
        return x+w*u,y+w*v
    p.poly([at(-.08,-18),at(.79,-19),at(1.04,-12),at(1.07,8),at(.83,19),
            at(.47,16),at(.04,20),at(-.09,9)],paper,cloth,1.65)
    if p.detail>=2:
        p.line([at(.97,-10),at(.77,0),at(.54,-9)],cloth,1)
        p.line([at(.03,-18),at(.08,0),at(.08,19)],soil,1)
    for i,(elbow,hand) in enumerate(zip(elbows,hands)):
        arm_start=at(.86,(-1 if i==0 else 1)*12)
        cuff=mix(arm_start,elbow,.8)
        p.path([arm_start,cuff],15*size,paper,cloth,1.15)
        p.path([cuff,elbow,hand],7*size,paper,skin,1)
    x,y=nx+look*7*size,ny-17*size
    def f(a,b): return x+a*size*look,y+b*size
    p.poly([f(-11,-11),f(3,-15),f(11,-9),f(11,-2),f(15,3),f(12,5),
            f(11,11),f(5,16),f(-3,15),f(-10,6)],paper,skin,1.2)
    p.poly([f(-30,-9),f(-5,-31),f(4,-33),f(33,-12),f(9,-8),f(-16,-6)],paper,soil,1.35)
    if p.detail>=2:
        p.dot(*f(8,-1),mid,1)
        p.line([f(-5,-28),f(-21,-10)],soil,.85)
        p.line([f(2,-29),f(18,-12)],soil,.8)
        p.line([f(-9,-6),f(0,14),f(6,14)],soil,.8)

def palm(p,point,reach):
    x,y=point; s=reach
    p.poly([(x-4*s,y+3),(x-5*s,y-3),(x+1*s,y-5),(x+5*s,y-11),
            (x+7*s,y-10),(x+5*s,y-4),(x+13*s,y-8),(x+15*s,y-6),
            (x+6*s,y+2),(x+1*s,y+4)],paper,skin,1)
    if p.detail>=3: p.line([(x+4*s,y),(x+11*s,y-6)],skin,.7)

def water_at_foot(p,foot):
    x,y=foot
    for dx,w in ((-12,21),(12,15)):
        p.line(arc(x+dx,y+2,w,3.7,12,141),sea,.9)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    catch=[(585,205),(601,212)] if edit else [(565,172),(598,181)]
    throw=[(716,150),(741,183)]
    if p.on(1,4): distance(p)
    if p.on(2,3): field(p)
    if p.on(2,2): bank(p)
    if p.on(3,2):
        farmer(p,(820,235),(802,157),[(789,270),(853,265)],[(769,331),(875,348)],
               [(756,168),(775,203)],throw,-1,.97)
        farmer(p,(490,291),(505,207),[(464,339),(528,340)],[(450,396),(553,403)],
               [(541,210),(548,241)],catch,1,1.07)
        if p.detail>=4:
            for foot in ((450,396),(553,403)): water_at_foot(p,foot)
    if p.on(3,1):
        bundle=(594,204) if edit else (660,137)
        rice(p,*bundle,64,-.64 if edit else .79,10,True,True)
        for hand in throw: palm(p,hand,-1)
        for hand in catch: palm(p,hand,1)
    if p.on(4,3):
        hands=[(309,522),(392,474)]
        farmer(p,(174,349),(312,392),[(152,426),(224,429)],[(124,512),(208,530)],
               [(316,457),(355,433)],hands,1,1.37)
        rice(p,310,526,40,-.16,4,True)
        rice(p,391,471,50,.77,8,True)
        for x,y in hands:
            for j in range(3):
                p.line(bez((x-6+j*3,y-4),(x-6+j*3,y+3),(x-2+j*3,y+5)),skin,1.05)
        if p.detail>=4:
            for foot in ((124,512),(208,530),(310,526)): water_at_foot(p,foot)
    return p.finish()

if __name__=='__main__':
    save(draw)
