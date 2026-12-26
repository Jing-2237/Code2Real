"""李子坝跨座式单轨。以梁顶曲线作运行基准，按车身的完整窗距裁在站口。"""
from pencil import *

mouth,car_length=307,222

def beam_top(x):
    a=x-mouth
    return 295-.125*a+.00047*a*a

def city(p):
    for x,y,w in [(416,155,99),(520,209,98),(623,114,103),(750,189,88),(837,80,131)]:
        p.poly([(x-7,549),(x+6,y),(x+w-14,y-13),(x+w+10,y-2),(x+w+27,535)],paper,light,1.1)
        if p.detail>=2:
            for j in range(11):
                for k in range(4):
                    a=x+14+k*(w-29)/4
                    b=y+10+j*31-1.9*k
                    if b<510:
                        p.poly([(a,b),(a+9,b-1),(a+9,b+9),(a,b+10)],None,light,.65)
            p.line([(x+w-14,y-12),(x+w,510)],light,.9)
    p.line([(0,549),(169,503),(315,491),(396,504),(510,478),
            (614,456),(743,470),(810,433),(921,445),(960,417)],leaf,1.4)

def station(p):
    # 临街立面与山侧侧墙不共面；洞口的框架露在第二节的上下方。
    p.poly([(-8,-15),(302,-11),(424,67),(423,447),(302,509),(-8,528)],paper,mid,1.9)
    p.line([(301,-10),(306,171),(307,321),(302,508)],mid,1.5)
    p.poly([(246,170),(307,164),(422,208),(423,299),(307,329),(246,332)],paper,ink,2.1)
    if p.detail>=2:
        for j in range(7):
            y=-22+j*63
            if 140<y<325:
                continue
            p.line([(-3,y+20),(300,y),(420,y+45*(1-y/500))],light,1)
            for k in range(6):
                a=7+k*48
                b=y+24-3*k
                p.poly([(a,b),(a+28,b-2),(a+28,b+22),(a,b+24)],paper,mid,.85)
                if p.detail>=4:
                    p.line([(a+17,b),(a+17,b+21)],light,.7)
    if p.detail>=3:
        for shift in (6,13):
            p.line([(249,171+shift),(307,165+shift),(419,208+shift)],mid,.9)
        p.line([(307,174),(309,291),(421,267)],mid,1)
    if p.detail>=4:
        for j in range(7):
            x=325+j*13
            p.line([(x,176+(x-307)*.37),(x,190+(x-307)*.38)],light,.7)

def guideway(p,local):
    lo,hi=(405,688) if local else (mouth-45,986)
    xs=np.linspace(lo,hi,81)
    if not local:
        x=821
        p.poly([(x-26,beam_top(x)+20),(x+26,beam_top(x)+19),
                (x+43,603),(x+11,603)],paper,mid,1.7)
    def edge(x,t):
        return x,beam_top(x)+t*(19+.042*(x-mouth))
    p.poly([edge(x,0) for x in xs]+[edge(x,1) for x in xs[::-1]],paper,mid,2)
    if p.detail>=2:
        p.line([edge(x,.23) for x in xs],light,1)
        for x in range(int(lo)+38,int(hi),118):
            p.line([edge(x,.25),edge(x-2,.96)],mid,.8)

def carriage(p,nose,lead,clip):
    tail=nose-car_length
    start=max(clip,tail)
    if start>=nose:
        return
    def at(x,z):
        u=(x-tail)/car_length
        base=(1-u)*beam_top(tail)+u*beam_top(nose)
        return x,base-z*(1+.0009*(x-mouth))
    def panel(left,right,low,high,c,w=1):
        left=max(left,start)
        if right>left:
            p.poly([at(left,low),at(left,high),at(right,high),at(right,low)],paper,c,w)
    p.poly([at(start,1),at(start,69),at(start+3,76),at(nose-7,76),
            at(nose,70),at(nose,1)],paper,ink,1.9)
    if p.detail>=2:
        for j in range(4):
            a=tail+8+j*52
            panel(a,a+29,32,66,sea,1.3)
            panel(a+32,a+47,12,67,mid,1)
            panel(a+35,a+44,37,62,sea,.75)
            if p.detail>=4 and a+21>=start:
                p.line([at(max(start,a+5),39),at(a+21,61)],light,.68)
        for h,c in ((22,leaf),(19,leaf),(6,mid)):
            p.line([at(start,h),at(nose,h)],c,1)
    if not lead:
        return
    x,y=at(nose,0)
    front=[at(nose-3,75),(x+21,y-91),(x+45,y-77),(x+53,y-40),
           (x+50,y-14),(x+36,y-2),(x+8,y+3),at(nose,2)]
    p.poly(front,paper,ink,2)
    p.poly([(x+1,y-80),(x+19,y-82),(x+39,y-70),(x+45,y-44),
            (x+5,y-48)],paper,sea,1.7)
    if p.detail>=3:
        p.poly([(x+4,y-12),(x+26,y-13),(x+44,y-22),(x+39,y-2),
                (x+27,y+4),(x+25,y-1),(x+13,y+1),(x+12,y+7),(x+5,y+7)],paper,mid,1.5)
        for a,b in ((8,-29),(38,-34)):
            p.oval(x+a,y+b,3.8,2.7,paper,gold,.9)
        p.line([(x+15,y-49),(x+30,y-60)],mid,.85)

def phone(p):
    p.poly(bez((73,611),(127,573),(153,532),(171,510))+
           [(195,495),(215,495),(215,534),(180,551),(132,611)],paper,red,1.6)
    p.poly([(162,478),(288,460),(298,522),(173,543)],paper,ink,2)
    p.poly([(169,482),(282,466),(289,517),(178,536)],None,mid,1)
    p.oval(275,492,5,7,None,sea,1)
    p.poly(bez((143,546),(152,515),(166,509),(178,496))+
           bez((178,496),(182,489),(191,494),(186,508))+
           [(174,527),(173,538)],paper,red,1.5)
    if p.detail>=4:
        p.line([(177,518),(182,507)],gold,.8)
        p.line([(206,496),(218,492),(237,487),(249,489)],light,.8)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    if p.on(1,4):
        city(p)
    if p.on(2,3):
        station(p)
    if p.on(2,1):
        guideway(p,not p.on(2,2))
    if p.on(3,1):
        nose=mouth+car_length+46+car_length*.5*edit
        if p.on(3,2):
            carriage(p,nose-car_length-6,False,mouth)
            p.line([(nose-car_length-5,beam_top(nose-car_length)-57),
                    (nose-car_length,beam_top(nose-car_length)-56)],mid,1.6)
        carriage(p,nose,True,nose-75 if not p.on(3,2) else mouth)
    if p.on(2,3):
        p.poly([(-2,190),(mouth,166),(mouth,331),(-2,351)],paper,mid,1.5)
        if p.detail>=2:
            for j in range(2):
                for k in range(7):
                    x=5+43*k
                    y=201-3*k+55*j
                    p.poly([(x,y),(x+28,y-2),(x+28,y+23),(x,y+26)],None,mid,1)
    if p.on(4,4):
        phone(p)
    return p.finish()

if __name__=='__main__':
    save(draw)
