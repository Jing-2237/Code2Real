"""宫岛大鸟居。柱脚定位于水面；舟、船夫和尾波使用同一船身坐标。"""
from pencil import *

posts = [(270, 429, 143, 22), (656, 402, 118, 20)]

def coast(p):
    ridge = [(0,257),(66,232),(101,238),(179,217),(243,239),(311,205),
             (408,177),(467,194),(523,235),(599,227),(672,201),(756,222),
             (834,183),(877,202),(960,191)]
    p.line(ridge, leaf, 1.6)
    p.line([(0,311),(157,310),(320,314),(553,308),(783,311),(960,302)], sea)
    if p.detail >= 2:
        for j in range(21):
            x=9+j*46+12*sin(1.7*j)
            y=303+2*cos(j)
            if j%3:
                p.line([(x,y),(x+3,y-3),(x+9,y-3),(x+12,y)],light,.8)
            else:
                p.line([(x,y),(x+8,y-2),(x+15,y-1),(x+22,y-3)],leaf,.8)
        for x,y in ridge[2:-1:2]:
            p.line([(x,y+3),(x+15,y+12),(x+22,y+11),(x+40,y+22)],light,.7)
    if p.detail >= 4:
        p.ripple(0,324,955,270,132,41,sea)
    for x,y,top,r in posts if p.on(2,4) else ():
        for j in range(5 if p.detail<4 else 30):
            h = j*(13 if p.detail<4 else 4.8)
            delta=sin(1.8*j)*(4+.23*j)
            a=x-r*(.32+.47*abs(sin(3.5+j)))+delta
            b=x+r*(.28+.74*abs(cos(.83*j)))+delta
            p.line([(a,y+7+h),(mix((a,0),(b,0),.55)[0],y+6+h),
                    (b,y+6+h+.8*sin(j))],red,.8)

def post(p,x,y,top,r,main=False):
    # 粗楠木柱微向内收，根部不画成规则钢管。
    sides = [(x-r*.72,top),(x-r*.82,top+42),(x-r,y-28),(x-r*1.1,y),
             (x-r*.3,y+2),(x+r*.22,y+1),(x+r,y-1),(x+r*.91,y-47),(x+r*.74,top)]
    p.poly(sides,paper,red,2)
    if p.detail>=3:
        for k in (-.48,.19,.56) if main else (-.26,):
            p.line(bez((x+r*k,top+11),(x+r*k+3,y-100),(x+r*k-2,y-16)),gold,.7)
        p.line(arc(x,y+1,r+6,3,4,175),sea,.9)

def bracket(p,x,y,back):
    direction=1 if back else -1
    end=x+direction*74
    z=y-direction*34
    p.poly([(x,y-6),(end,z-6),(end,z+2),(x,y+3)],paper,red)
    if p.detail>=3:
        p.line([(end-direction*11,z+5),(end-direction*14,z+17),(x+direction*19,y+12)],gold,.9)

def lintel(p):
    def level(x):
        t=(x-100)/727
        return 77-41*t+27*4*t*(1-t)
    xs=np.linspace(100,827,70)
    top=[(x,level(x)) for x in xs]
    p.poly(top+[(x,level(x)+8+12*sin(pi*(x-100)/727)) for x in xs[::-1]],paper,ink,2.2)
    inner=np.linspace(117,811,65)
    p.poly([(x,level(x)+9+12*sin(pi*(x-100)/727)) for x in inner]
           +[(x,level(x)+27+14*sin(pi*(x-100)/727)) for x in inner[::-1]],paper,red,1.9)
    p.poly([(158,209),(772,169),(772,184),(158,225)],paper,red,2)
    p.poly([(449,126),(493,123),(492,188),(450,190)],paper,gold)
    if p.detail>=2:
        p.line([(x,level(x)+4) for x in xs], mid,.85)
        p.line([(161,220),(770,180)],gold,.75)
        p.poly([(454,130),(487,128),(486,183),(455,185)],None,mid,.9)
    if p.detail>=3:
        for x in (236,624):
            y=level(x)+30
            p.poly([(x,y),(x+65,y-4),(x+59,y+5),(x+6,y+8)],paper,red,1.1)
        for t in (.18,.33,.52,.71,.86):
            x=100+727*t
            p.line([(x,level(x)+1),(x+2,level(x)+5)],mid,.7)

def boat_point(u,v,edit):
    u += 109*edit
    return 376+u,418+.205*u+v

def wake(p,edit):
    def at(u,v):
        return boat_point(u,v,edit)
    # 尾波只切开同一平面的柱影，在立柱后方绘制。
    wakes=[bez(at(-2,3),at(-52,-5),at(-164,-33)),bez(at(15,8),at(-65,24),at(-181,41))]
    p.poly(wakes[0]+wakes[1][::-1],paper,None)
    for edge in wakes:
        p.line(edge,sea,1.1)
    for j in range(8 if p.detail>=4 else 2):
        x=-13-j*18
        p.line(bez(at(x-9,-2+j),at(x,3+j),at(x+5,1+j)),sea,.8)

def boat(p,edit):
    def at(u,v):
        return boat_point(u,v,edit)
    stern_only = not p.on(3,2)
    length=56 if stern_only else 218
    for u in ([] if stern_only else (89,131,166)):
        # 坐姿的乘客只有肩和头高出舷缘。
        x,y=at(u,-21)
        p.poly(bez((x-10,y+11),(x-12,y-10),(x+8,y-11),(x+11,y+10)),paper,mid,1.2)
        p.oval(x+1,y-12,4.7,6.6,paper,gold,1)
        if p.detail>=3:
            p.line([(x-8,y-12),(x,y-19),(x+9,y-14)],gold,1)
            p.line([(x+4,y-4),(x+7,y+1),(x+12,y+2)],mid,1)
    x,y=at(27,0)
    p.line([(x-9,y-8),(x-1,y-28),(x+8,y-9)],ink,1.6)
    p.poly([(x-4,y-28),(x-8,y-48),(x-2,y-54),(x+7,y-48),(x+5,y-28)],paper,mid)
    p.oval(x-4,y-58,5,6,paper,gold)
    if p.detail>=3:
        p.line([(x-12,y-58),(x-5,y-64),(x+5,y-60),(x+8,y-57)],gold,1)
    p.line([(x+5,y-48),(x-6,y-37),at(0,-38)],mid,1.6)
    p.line([(x-6,y-47),(x-11,y-42),at(-4,-35)],mid,1.4)
    sheer=bez(at(-7,-22),at(length*.36,-7),at(length*.78,-7),at(length,-28))
    keel=bez(at(length,-28),at(length*.89,4),at(length*.47,10),at(3,2))
    p.poly(sheer+keel,paper,ink,2)
    if p.detail>=2:
        p.line(bez(at(-4,-17),at(length*.48,2),at(length*.74,-1),at(length-4,-20)),gold,1)
    if p.detail>=4:
        for t in (.11,.31,.53,.74,.89):
            p.dot(*at(length*t,-10+5*sin(pi*t)),mid,.75)
    if p.detail>=3:
        p.line([at(10,-48),at(-4,-35),at(-38,8)],ink,1.6)
        p.poly([at(-35,2),at(-39,13),at(-45,16),at(-41,6)],paper,mid,1)
        p.line(arc(*at(-42,13),10,2.5,8,287),sea,1)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    if p.on(1,4):
        coast(p)
    if p.on(4,4):
        wake(p,edit)
    if p.on(2,3):
        for x,y,t,r in posts:
            post(p,x+54,y-23,t+99,8)
            bracket(p,x,t+138,True)
    if p.on(2,2):
        for x,y,t,r in posts:
            post(p,x,y,t-24,r,True)
    if p.on(2,3):
        lintel(p)
    if p.on(3,1):
        boat(p,edit)
    if p.on(4,3):
        for x,y,t,r in posts:
            post(p,x-54,y+24,t+166,10)
            bracket(p,x,t+143,False)
    return p.finish()

if __name__=='__main__':
    save(draw)
