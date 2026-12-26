"""赵州桥。石桥用一段圆弧作主券，桥肩小券和栏板在同一前立面排布。"""
from pencil import *

CENTER,WATER=480,369
def deck(x):
    return 170+.00033*(x-CENTER)**2+.018*(x-CENTER)


def arch(x,y,half,rise,t):
    rad=(half*half+rise*rise)/(2*rise)
    return x+half*t,y+rad-rise-(max(0,rad*rad-(half*t)**2))**.5


def vault(p,x,y,half,rise,main=False):
    ts=np.linspace(-1,1,77)
    rim=[arch(x,y,half,rise,t) for t in ts]
    # 后缘稍偏向右；几条径向接缝使拱腹的厚度可见。
    back=[(a+9+5*(1-t),b+8) for t,(a,b) in zip(ts,rim)]
    p.poly(rim+back[::-1],paper,mid)
    p.poly(back+[(back[-1][0],y+8),(back[0][0],y+8)],paper,None)
    p.line(rim,ink,2.1)
    p.line(back,light,1.3)
    if not main:
        # 肩孔下部是贴着主券上缘的斜石床；外端直墙比内端高。
        near_left=x<CENTER
        ends=[(x-half,y+(22 if near_left else 6)),(x+half,y+(6 if near_left else 22))]
        p.poly([rim[0],ends[0],ends[1],rim[-1]]+rim[::-1],paper,None,1.2)
        p.line(rim,ink,1.65)
        p.line(back,mid,1.2)
        p.line([rim[0],ends[0],ends[1],rim[-1]],mid,1.5)
        p.line([ends[0],(ends[0][0]+9,ends[0][1]-4),(ends[1][0]-1,ends[1][1]-4)],light,1.2)

    if p.detail>=2:
        outer=[arch(x,y,half+7,rise+7,t) for t in ts]
        p.line(outer,mid,1.5)
        if p.detail>=3:
            for t in np.linspace(-.98,.98,35 if main else 10):
                a=arch(x,y,half,rise,t)
                p.line([a,arch(x,y,half+7,rise+7,t)],mid,1.2)
            for i in range(5,74,6 if main else 18):
                p.line([rim[i],back[i]],light,1.2)


def bank(p):
    for i in range(33):
        x=i*32-36
        tree(p,x,342+2*sin(i),33+18*cos(i*1.13)**2,leaf)
    p.line([(0,346),(186,339),(471,344),(762,340),(960,349)],mid)
    p.ripple(0,354,950,239,93,15)


def parapet(p,x0,x1,offset,front):
    xs=np.linspace(x0,x1,39)
    base=[(x,deck(x)+offset) for x in xs]
    p.poly(base+[(x,y-10) for x,y in base[::-1]],paper,mid if front else light,1.3)
    if p.detail<3:
        return
    for x in xs[::2]:
        y=deck(x)+offset
        p.box(x-2.2,y-17,x+2.2,y,paper,mid,1.2)
        p.oval(x,y-18.5,3.1,2.5,paper,mid,1.2)
    if front:
        for x in xs[1::2]:
            y=deck(x)+offset
            p.line(bez((x-11,y-3),(x-6,y-11),(x,y-5),(x+9,y-7)),light,1.2)


def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,3)
    if p.on(1,3):
        bank(p)
    if p.on(2,1):
        end=914 if p.on(2,2) else 276
        xs=np.linspace(39,end,85)
        p.poly([(x,deck(x)) for x in xs]+[(end,WATER),(39,WATER)],paper,ink)
        if p.detail>=3:
            for off in (9,19,31):
                p.line([(x,deck(x)+off) for x in xs],light,1.2)
                for x in xs[(off//3)%4::4]:
                    p.line([(x,deck(x)+off),(x,deck(x)+off+8)],light,1.2)
        if end>300:
            vault(p,CENTER,WATER,355,150,True)
            if p.on(1,3):
                # 远岸在主洞的可见区域内延续。
                p.line([(159,344),(450,343),(801,341)],light,1.3)
                for i in range(21):
                    x=210+27*i
                    tree(p,x,343,14+10*sin(i*1.7)**2,leaf)
                p.ripple(214,349,519,18,22,8)
        for side in ((-1,1) if end>300 else (-1,)):
            for off,base,a,h in [(353,301,44,46),(269,247,28,31)]:
                vault(p,CENTER+side*off,base+side*5,a,h)
        if p.on(2,2):
            for i,t in enumerate(np.linspace(-.96,.96,38)):
                x,y=arch(CENTER,WATER,355,150,t)
                p.ripple(x-10,2*WATER-y-7,20,14,3,i,sea)
    if p.on(3,3):
        parapet(p,49,925,-12,False)
        x=149 if edit else 347
        y=deck(x)-3
        walker(p,x,y,49,0 if edit else 1,paper,red,arm=(x+10,y-23))
        p.line([(x+10,y-24),(x+17,y+3)],red,1.3)
        p.poly([(x+9,y-20),(x+14,y-21),(x+16,y-3)],paper,red,1.3)
        parapet(p,39,914,0,True)
    return p.finish()


if __name__=='__main__':
    save(draw)
