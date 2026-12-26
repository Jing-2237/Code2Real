"""虞姬梳妆。镜面与镜外人物共享右鬓、领口和指尖的局部坐标。"""
from pencil import *

jade, carmine, brass = '#397c80','#9e494f','#9c7736'
hair, silk = '#354c5a','#637f98'
TEMPLE, COLLAR = (67,-16),(32,110)

def dressing_room(p):
    for x in (30,116,870,924):
        p.line([(x,0),(x-7,479)],light,1)
    if p.detail>=2:
        for x in (892,912,939):
            p.line(bez((x,15),(x-20,121),(x+7,236),(x-5,390)),light,.9)
    p.line([(0,476),(955,492)],mid,1.4)

def mirror(p):
    p.poly([(266,30),(858,45),(844,495),(251,476)],paper,brass,2.1)
    p.poly([(278,43),(844,56),(832,480),(264,463)],paper,mid,1.5)
    p.line([(279,123),(840,136)],light,1)
    if p.detail>=2:
        for u,v in ((280,60),(829,69),(278,447),(820,459)):
            p.dot(u,v,brass,1.3)
        for x in (730,746,767):
            p.line(bez((x,56),(x-23,153),(x+14,236),(x-11,289)),light,.9)

def performer(p,reflected,edit):
    ox,oy,k=(579,228,1.16) if reflected else (98,185,1.48)
    def pt(u,v): return ox+k*u,oy+k*v
    def line(points,c,w=1.2): p.line([pt(*q) for q in points],c,w*k)
    def contour(points,c,w=1.6): p.poly([pt(*q) for q in points],paper,c,w*k)
    def oval(u,v,a,b,c,w=1.1): p.oval(*pt(u,v),a*k,b*k,paper,c,w*k)
    def dot(u,v,c): p.dot(*pt(u,v),c,1.25*k)
    def curve(*points,c=silk,w=1): line(bez(*points),c,w)
    if p.on(3,3):
        contour(bez((-55,75),(-66,105),(-129,109),(-158,155))+
                ([(-183,216),(154,216),(125,144)] if reflected else
                 [(-189,310),(181,310),(159,222),(125,144)])+
                bez((125,144),(101,114),(46,119),(39,74)),silk)
        if reflected:
            line([(-49,90),(-10,120),(40,93),(56,101),(-8,141),(-60,100)],brass,1.3)
        else:
            curve((-64,106),(-27,147),(19,145),(49,103),c=brass,w=1.7)
        if p.on(3,5,3):
            for s in (-1,1):
                for j in range(3):
                    u=s*(80+j*13)
                    curve((u,142),(u+s*15,129),(u+s*25,157),(u,157),c=jade)
                    curve((u,157),(u+s*10,155),(u+s*11,172),(u-3*s,171),c=carmine)
    contour(bez((-72,-29),(-76,-89),(29,-115),(65,-55))+
            bez((65,-55),(96,8),(57,70),(11,78))+
            bez((11,78),(-68,75),(-80,24),(-72,-29)),hair)
    if reflected:
        contour(bez((-57,-20),(-60,17),(-48,42),(-25,59))+
                bez((-25,59),(-4,79),(17,71),(36,51))+
                bez((36,51),(56,30),(63,-1),(53,-25))+
                [ (28,-43),(5,-33),(-18,-47),(-37,-34)],hair)
        for j in range(4):
            u=-44+j*22
            curve((u-6,-38),(u-8,-58),(u+7,-62),(u+13,-44),c=hair,w=1)
        for x,y in ((-33,-9),(21,-7)):
            curve((x-14,y-8),(x-3,y-16),(x+7,y-14),(x+14,y-12),c=hair,w=1.7)
            curve((x-16,y+4),(x-3,y-3),(x+8,y),(x+15,y+5),c=hair,w=1.5)
            if p.detail>=3:
                curve((x-13,y+4),(x,y+10),(x+8,y+6),(x+13,y+5),c=carmine)
                dot(x-1,y+3,hair)
                curve((x-15,y+1),(x-3,y-8),(x+12,y-5),c=carmine)
        line([(-6,0),(-11,18),(-14,23),(-7,25),(-3,24)],carmine)
        curve((-16,42),(-11,38),(-5,40),(-2,39),c=carmine)
        curve((-2,39),(2,42),(7,40),(12,42),c=carmine)
        curve((-16,42),(-6,52),(2,49),(12,42),c=carmine)
    elif p.detail>=2:
        for i in range(5):
            curve((-51+i*15,-24),(-68+i*15,5),(-42+i*9,54),(-5+i*4,66),c=mid)
        oval(1,52,38,19,hair)
    # 如意冠：连续云头、三瓣如意头、垂珠和两鬓簪花。
    line(bez((-69,-21),(-61,-100),(30,-107),(69,-24)),brass,1.7)
    for j in range(7 if p.detail>=3 else 3):
        count=7 if p.detail>=3 else 3
        angle=radians(204+132*j/(count-1))
        u,v=66*cos(angle),66*sin(angle)-19
        h=13+9*(1-abs(2*j/(count-1)-1))
        line([(u,v+5),(u,v-h+7)],brass)
        contour(bez((u,v-h+3),(u-14,v-h+6),(u-13,v-h-8),(u-5,v-h-6))+
                bez((u-5,v-h-6),(u-8,v-h-19),(u+8,v-h-19),(u+5,v-h-6))+
                bez((u+5,v-h-6),(u+15,v-h-9),(u+14,v-h+6),(u,v-h+3)),jade,1)
        if p.detail>=4:
            oval(u,v-h-3,2.4,3.5,brass,.8)
    for s in (-1,1):
        u,v=s*TEMPLE[0],TEMPLE[1]
        for i in range(6):
            angle=i*pi/3
            oval(u+8*cos(angle),v+8*sin(angle),5.5,5.8,carmine)
        oval(u,v,4,4,brass)
        if p.detail>=3:
            for j in range(3):
                a=u+s*(j*5-4); b=v+31+j*7
                line([(a,v+9),(a+s*2,b)],brass,.8)
                oval(a+s*2,b+3,2.6,4,jade,.8)
    if p.on(4,2):
        u,v=COLLAR if edit else TEMPLE
        wrist=(u+24,v+41)
        if p.on(4,3):
            elbow=(123,155) if edit else (139,126)
            contour(bez((91,131),(103,129),(elbow[0]-8,elbow[1]-10),elbow)+
                    bez(elbow,(elbow[0]+9,elbow[1]-4),(wrist[0]+15,wrist[1]+15),
                        (wrist[0]+10,wrist[1]+5))+[(wrist[0]-8,wrist[1]-1)]+
                    bez((wrist[0]-8,wrist[1]-1),(wrist[0]+5,wrist[1]+23),
                        (elbow[0]-18,elbow[1]-17),(elbow[0]-22,elbow[1]-6))+
                    [(89,155),(80,148)],silk)
            line([(wrist[0]-9,wrist[1]+3),(wrist[0]+9,wrist[1]+9)],brass)
        fingers=[(u+13,v+30),(u+8,v+24),(u+6,v+19),(u+8,v+16),(u+14,v+19),
                 (u+6,v+10),(u,v+2),(u+2,v),(u+9,v+4),(u+18,v+14),
                 (u+11,v+3),(u+14,v),(u+22,v+9),(u+26,v+18),(u+27,v+28),
                 (wrist[0]+7,wrist[1]),(wrist[0]-7,wrist[1]),(u+13,v+30)]
        contour(fingers,carmine,1.05)
        if p.detail>=4:
            line([(u+17,v+21),(u+20,v+27),(u+22,v+30)],carmine,.8)
        if p.detail>=5:
            line([(u+3,v+2),(u+6,v+3)],brass,.75)
            curve((u+16,v+31),(u+21,v+34),(u+25,v+32),c=mid,w=.7)

def comb(p):
    p.poly(bez((690,549),(710,538),(786,525),(812,528))+
           [(815,534),(693,557)],paper,brass,1.5)
    for j in range(23):
        x,y=696+j*5,554-j*.93
        p.line([(x,y),(x+1,y+13-(j%3)),(x+2.5,y)],brass,.85)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,5)
    if p.on(1,5): dressing_room(p)
    if p.on(1,4):
        p.poly([(-5,452),(960,476),(960,592),(-5,552)],paper,brass,1.6)
        p.line([(0,562),(960,602)],mid,1.4)
    if p.on(2,3): mirror(p)
    if p.on(3,1): performer(p,True,edit)
    if p.on(5,4): comb(p)
    if p.on(3,3): performer(p,False,edit)
    return p.finish()

if __name__=='__main__':
    save(draw)
