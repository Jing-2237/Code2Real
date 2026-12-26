"""Tunnel View。移动云带上缘就能改变半穹顶的露出量，两侧近崖各有独立轮廓。"""
from pencil import *

lip=(734,270)

def far_peak(p,edit):
    p.line([(292,307),(354,269),(401,280),(431,248),(462,246),(498,217),
            (540,230),(575,212),(628,232),(654,209),(699,221)],light,1)
    crown=bez((506,211),(518,199),(532,202),(540,210))
    back=bez((540,210),(554,223),(558,244),(580,263))
    p.poly([(465,299),(482,268),(502,247),(506,211)]+crown+back+
           [(611,298),(609,343),(468,343)],paper,mid,1.6)
    if p.detail>=2:
        for pts in [[(506,212),(516,237),(509,263),(500,278)],[(516,212),(527,222),(536,238)],
                    [(483,275),(495,268),(503,248)]]:
            p.line(pts,light,.85)
    # 只遮住峰腰；山前的窄隙一直保留。
    top=241+29*edit
    xs=np.linspace(391,672,90)
    edge=[(x,top+4*sin(x*.052)+4*sin(x*.023)) for x in xs]
    p.poly(edge+[(672,357),(391,357)],paper,None)
    p.line(edge,light,.9)
    if p.on(1,4):
        p.line(bez((369,302),(433,284),(483,299),(527,286)),light,.85)
        p.line(bez((548,283),(596,265),(649,282),(671,271)),light,.7)

def rock_face(p,left):
    if left:
        outline=[(-8,86),(46,85),(96,99),(135,99),(155,112),(188,115),(214,125),
                 (242,129),(265,142),(275,158),(283,246),(294,282),(316,307),(321,323),
                 (389,367),(432,383),(484,434),(-8,451)]
        seams=[[(265,147),(266,179),(276,218),(278,266),(289,286)],
               [(238,135),(246,175),(240,220),(243,262),(232,293)],
               [(213,131),(209,166),(219,202),(208,249)],[(160,119),(171,150),(156,198),(151,239)],
               [(123,111),(120,158),(98,209)],[(196,167),(180,210),(177,245),(152,281)],
               [(314,326),(303,342),(311,359)],[(348,347),(341,370),(320,387)]]
    else:
        outline=[(451,439),(519,383),(561,351),(609,326),(647,283),(687,270),
                 (702,263),lip,(747,250),(761,245),(773,209),(790,200),(805,172),
                 (827,170),(842,185),(862,160),(884,153),(903,146),(921,126),(963,120),(963,464)]
        seams=[[(808,177),(808,207),(784,234),(777,273),(763,306)],
               [(832,177),(820,216),(824,260),(794,309)],
               [(880,160),(863,205),(871,241),(850,270)],
               [(922,138),(909,176),(926,211),(900,249)],
               [(697,270),(679,285),(670,310),(645,335)],
               [(755,254),(750,280),(756,307),(742,332)]]
    p.poly(outline,paper,mid,1.85)
    if p.detail>=2:
        for pts in seams:
            p.line(pts,mid,1)
    if p.detail>=4:
        for j,pts in enumerate(seams):
            x,y=pts[1]
            for k in range(4):
                dy=(k*13+j*3)%31
                p.line([(x-4-3*k,y+dy),(x-5-3*k,y+dy+6),(x-8-2*k,y+dy+15)],light,.7)

def falls(p):
    x,y=lip
    a=bez((x-5,y),(x-4,y+16),(x-9,y+49),(x-11,y+69))
    b=bez((x+4,y),(x+2,y+20),(x-1,y+48),(x-8,y+70))
    p.poly(a+b[::-1],paper,None)
    p.line(a,sea,1.3)
    p.line(b,sea,1.1)
    if p.detail>=3:
        # 下段失去连续边缘，短弧之间逐渐只剩离散雾滴。
        rng=np.random.default_rng(72)
        for i in range(65):
            t=rng.uniform(0,1)
            cx=x-10-60*t*t
            cy=y+65+71*t
            xx=cx+rng.normal()*2.8*(1+3*t)
            yy=cy+rng.normal()*3*t
            if i%3==0 and t<.8:
                p.line(bez((xx,yy),(xx-1,yy+3),(xx-2-4*t,yy+6)),sea,.68)
            else:
                p.dot(xx,yy,sea,.62+.25*(1-t))
        p.line([(x-6,y-1),(x+5,y-1)],mid,.85)
    else:
        p.line(bez(a[-1],(x-16,y+98),(x-56,y+126)),light,.85)

def forest(p):
    rng=np.random.default_rng(27)
    def rim(x):
        return 425-93*((x-462)/500)**2+8*sin(x*.019)+3*cos(x*.058)
    profile=[]
    for x in range(-6,970,4):
        y=rim(x)-rng.uniform(0,5)
        profile.append((x,y))
    p.poly(profile+[(978,610),(-8,610)],paper,None)
    p.line(profile,leaf,1.1)
    if p.detail>=2:
        for j in range(300 if p.detail==4 else 125):
            x=rng.uniform(-5,965)
            d=rng.uniform(0,1)
            y=rim(x)+d*(606-rim(x))
            h=(3+15*d**1.8)*rng.uniform(.6,1.4)
            if sin(.038*x+.071*y)>-.56 or j%6==0:
                p.line([(x-.22*h,y),(x+.06*h,y-h),(x+.23*h,y-.16*h)],leaf,.68)
                if p.detail>=3 and h>8:
                    p.line([(x,y-.77*h),(x-.28*h,y-.25*h)],leaf,.7)
    if p.detail>=3:
        for x,y,h in [(14,622,169),(43,588,65),(88,599,88),(144,621,136),
                      (211,610,68),(279,619,82),(316,606,50),(404,611,48),
                      (564,609,48),(640,608,73),(731,620,116),(778,607,81),
                      (841,619,170),(882,608,94),(949,620,187)]:
            p.line([(x-1,y-h),(x+1,y)],mid,1.1)
            for j in range(1,13):
                b=y-h+h*j/13
                for s in (-1,1):
                    width=h*(.016+.135*j/13)*rng.uniform(.69,1.3)
                    tip=b+width*.47+rng.uniform(-2,3)
                    p.line([(x,b-3),(x+s*width*.43,b+width*.34),
                            (x+s*width*.8,tip+1),(x+s*width,tip-1)],leaf,1.05)
                    if p.detail>=4:
                        for t in (.44,.73):
                            xx=x+s*width*t
                            yy=b+width*.37*t
                            p.line([(xx,yy),(xx+s*width*.12,yy+3+width*.16)],leaf,.75)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    if p.on(1,3):
        far_peak(p,edit)
    if p.on(2,3):
        rock_face(p,True)
    if p.on(2,2):
        rock_face(p,False)
    if p.on(3,1):
        falls(p)
    if p.on(4,4):
        forest(p)
    return p.finish()

if __name__=='__main__':
    save(draw)
