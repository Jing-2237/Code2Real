"""居里在窗边观察玻璃器皿。前景两只瓶的高度可互换。"""
from pencil import *

glass = '#5891a0'
silver = '#91a8af'
graphite = '#3f5867'
warm = '#906953'

def room(p):
    for x in (32,165,299):
        p.box(x,-9,x+116,311,None,light,1.25)
        if p.detail>=2:
            p.line([(x,116),(x+116,116)],light)
            p.line([(x+3,1),(x+3,308)],silver,.8)
    for y in (82,212,356):
        p.line([(742,y),(960,y+15)],light)
        if p.detail>=3:
            p.line([(760,y+4),(958,y+19)],silver,.8)

def lab_bench(p):
    p.poly([(-10,383),(952,439),(977,548),(0,474)],paper,mid)
    p.line([(0,483),(957,555)],mid)
    for x,y in ((65,365),(101,368),(802,410)):
        p.poly([(x-9,y),(x-7,y-29),(x-3,y-33),(x-3,y-46),
                (x+4,y-46),(x+4,y-33),(x+8,y-29),(x+10,y)],paper,light,1)
    if p.detail>=3:
        p.line([(9,455),(249,469)],silver,1)
        p.line([(812,503),(941,518)],silver,1)

def face(p):
    # 侧面从发际到下巴，眼睑向左下的小杯倾斜。
    p.oval(681,152,48,44,paper,graphite,1.9)
    p.poly(bez((497,125),(497,73),(595,46),(648,103))+
           bez((648,103),(685,138),(646,214),(598,224))+
           [(598,263),(568,296),(521,269),(526,238)]+
           bez((526,238),(516,244),(498,236),(497,224))+
           [(493,215),(485,211),(486,205),(493,201),(481,199),
            (483,190),(468,185),(478,169),(485,155),(485,141)],paper,graphite,2)
    p.poly(bez((486,143),(468,70),(544,40),(595,60))+
           bez((595,60),(645,61),(683,116),(662,162))+
           bez((662,162),(653,192),(632,210),(609,217))+
           bez((609,217),(610,184),(593,167),(571,152))+
           bez((571,152),(549,128),(548,103),(520,105))+
           [(500,120)],paper,graphite,1.9)
    p.line(bez((487,151),(500,144),(516,152)),graphite,1.9)
    p.line(bez((486,160),(498,153),(511,159)),graphite,1.5)
    if p.detail>=2:
        p.dot(492,160,graphite,1.8)
        p.line(bez((487,162),(497,165),(507,160)),mid,.9)
        p.line(bez((480,184),(486,182),(488,185)),warm,1)
        p.line(bez((486,205),(494,201),(505,203)),warm,1.2)
        p.line(bez((491,211),(498,210),(501,208)),warm,.8)
        p.line(bez((576,165),(597,147),(604,169),(585,189)),warm,1.1)
        p.line(bez((581,171),(592,162),(591,177),(586,179)),mid,1)
        for j in range(6):
            p.line(bez((505+j*4,111-j*3),(544+j*3,66+j*2),
                       (606+j*5,74+j*10),(655-j*2,118+j*12)),mid,1)
        for j in range(3):
            p.line(bez((540+j*5,106),(566+j*5,119),(579+j*5,148)),silver,.8)
        for j in range(3):
            p.line(arc(680,151,30+4*j,21+5*j,-89,149),mid,.9)
    if p.detail>=3:
        for x,y,w in ((492,169,16),(511,159,9),(495,135,17),(495,182,10),(508,210,17),(525,230,23)):
            p.line(bez((x,y),(x+w*.5,y+3),(x+w,y-4)),light,.9)
        p.line(bez((531,239),(550,241),(570,215)),silver,1)

def coat(p):
    p.poly(bez((513,250),(460,260),(432,314),(417,368))+
           [(385,435),(406,488),(730,503),(718,423)]+
           bez((718,423),(697,294),(645,258),(596,236))+
           [(567,278)],paper,graphite)
    p.line([(500,260),(521,316),(560,282),(596,300),(607,249)],graphite)
    if p.detail>=2:
        p.line(bez((560,284),(530,357),(535,441),(523,493)),mid,1.4)
        for j in range(4):
            p.oval(546-j*3,321+j*40,2.2,2.8,None,mid,.9)
        for x in (646,657,672):
            p.line(bez((622,265),(x,299),(x+18,362)),light,1)
    p.poly(bez((496,298),(470,305),(466,356),(440,385))+
           [(374,312),(344,348)]+bez((344,348),(378,411),(410,458),(439,458))+
           bez((439,458),(464,452),(506,380),(510,336)),paper,graphite)
    p.line([(346,346),(369,314),(382,324),(358,357)],mid,1.2)

def held_vessel(p):
    p.poly([(325,184),(377,184),(372,241),(366,247),(338,247),(330,241)],paper,glass,1.65)
    p.oval(351,184,26,5,None,glass,1.6)
    if p.detail>=3:
        p.line(arc(351,187,22,3.5,8,170),silver,1)
        p.line(bez((335,224),(351,229),(371,225)),glass,1)
        p.line([(334,193),(337,219)],silver,1)
        p.line([(369,194),(366,212)],silver,.9)
        p.line(arc(351,241,18,3,0,176),glass,.8)
    p.poly(bez((347,337),(328,318),(315,284),(312,254))+
           [(311,236),(318,218),(329,214),(335,217),(332,224),(324,230),
            (329,233),(341,227),(348,229),(347,235),(331,244),(343,240),
            (349,243),(346,248),(335,254),(347,252),(350,256),(340,263),
            (349,266),(360,254),(366,239),(371,235),(376,239),(373,255),
            (358,276),(349,285),(376,316)],paper,warm,1.6)
    if p.detail>=3:
        for x,y in ((318,237),(323,250),(330,265),(345,275)):
            p.line([(x,y),(x+5,y+2)],light,.8)
        p.line(bez((325,280),(329,297),(347,317)),light,1)
    if p.detail>=4:
        p.line(arc(351,183,23,3.8,188,275),graphite,1.2)
        p.dot(375,184,glass,1.25)

def foreground_bottle(p,x,top,width):
    neck=.37*width
    base=556
    shoulder=top+(base-top)*.38
    left=[(x-neck,top),(x-neck,shoulder-22)]+bez((x-neck,shoulder-22),
          (x-neck,shoulder-8),(x-width,shoulder),(x-width,shoulder+33))+[(x-width,base)]
    right=[(2*x-a,b) for a,b in reversed(left)]
    p.poly(left+arc(x,base,width,16,180,0)+right,paper,silver,1.6)
    p.oval(x,top,neck+4,8,None,silver,1.7)
    if p.detail>=2:
        p.line(arc(x,top+6,neck+3,7,-8,186),silver,1)
    if p.detail>=3:
        p.line(bez((x-width+6,base-17),(x-width+8,shoulder+42),(x-width+5,shoulder+21),(x-neck-13,shoulder-1)),silver,1.15)
        p.line(arc(x,base-4,width-8,11,15,148),silver,1)
    if p.detail>=4:
        for offset in (-1,1):
            u=x+offset*width*.67
            p.line(bez((u-offset*12,base-61),(u,base-56),(u+offset*15,base-57)),silver,.9)
        for t in (.16,.35,.6,.81):
            p.dot(x+width-6,shoulder+t*(base-shoulder),silver,1)
        p.line(arc(x,top-2,neck+8,10,192,262),light,.8)
        p.line(arc(x,base-11,width-5,13,14,53),glass,1)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    if p.on(1,4): room(p)
    if p.on(2,3): lab_bench(p)
    if p.on(3,3): coat(p)
    if p.on(3,1): face(p)
    if p.on(3,2): held_vessel(p)
    if p.on(2,3):
        p.poly([(0,463),(960,507),(960,528),(0,481)],paper,mid,1.25)
    if p.on(4,4):
        foreground_bottle(p,146,304 if edit else 91,106)
        foreground_bottle(p,844,91 if edit else 304,97)
    return p.finish()

if __name__=='__main__':
    save(draw)
