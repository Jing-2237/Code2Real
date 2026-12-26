"""荡料入帘。以竹帘为坐标，水线垂落至固定槽面，两处握边跟着帘动。"""
from pencil import *

bamboo,water,fiber,skin='#9d773e','#568394','#799990','#985e46'
front_left,front_right=(168,338),(680,402)
back_left,back_right=(302,225),(778,276)

def workshop(p):
    for x in (16,82,148,913):
        p.line([(x,8),(x,274)],light,1.4)
    for y in (33,127,221):
        p.line([(12,y),(165,y+4)],light,1)
    p.line([(863,10),(860,284)],light)
    if p.detail>=2:
        p.line([(3,289),(172,288),(214,253)],light,.9)

def artisan(p):
    p.poly(bez((332,270),(332,187),(325,130),(397,106))+
           [(441,89),(528,93),(587,101)]+bez((587,101),(659,112),(699,162),(700,277)),
           paper,mid,1.7)
    p.poly(bez((450,20),(473,-6),(528,0),(546,22))+
           [(551,49),(543,65),(537,85),(520,98),(501,104),(482,99),
            (466,83),(457,70),(450,61)],paper,skin,1.45)
    p.poly(bez((448,49),(431,1),(468,-16),(502,-8))+
           bez((502,-8),(533,-10),(558,8),(556,48))+
           [(548,60),(539,40),(513,30),(476,36),(458,55)],paper,ink,1.5)
    if p.detail>=2:
        p.line(bez((471,59),(479,56),(488,61)),ink,1.1)
        p.line(bez((510,61),(522,58),(532,56)),ink,1.1)
        p.line([(498,63),(497,79),(505,80)],mid,1)
        p.line(bez((491,90),(504,86),(516,88)),skin,.9)
        for i in range(3):
            p.line(bez((458+i*14,33),(471+i*11,19),(488+i*9,15)),mid,.9)
        p.line([(435,97),(497,150),(545,102)],mid,1.5)
        p.line([(497,150),(465,216)],mid,1.3)
    if p.detail>=3:
        for x in (394,413,595,612):
            p.line(bez((x,128),(x-8,159),(x+3,184)),light,1)

def vat(p):
    outer=[(22,475),(223,258),(930,323),(833,566)]
    inner=[(55,463),(235,277),(903,335),(817,544)]
    p.poly(outer,paper,bamboo,2)
    p.poly(inner,paper,mid,1.5)
    if p.detail>=2:
        for x,y,w in ((144,404,47),(597,468,54),(332,478,63),(739,457,69),(808,383,37)):
            p.line(bez((x,y),(x+w*.5,y-3),(x+w,y+2)),light,1)
        for i in range(12):
            x=90+i*56; y=466+i*5.5
            p.dot(x,y,bamboo,1)

def arms(p,mat,lift):
    for u,s,shoulder in ((0,-1,(365,136)),(1,1,(643,137))):
        hand=mat(u,.51)
        ex,ey=shoulder[0]+51*s,193-lift*.34
        x,y=hand
        p.poly(bez(shoulder,(shoulder[0]+25*s,126),(ex+20*s,ey-27),(ex+17*s,ey+9))+
               [(ex-9*s,ey+21),(shoulder[0]-5*s,168)],paper,mid,1.65)
        p.line([(ex+18*s,ey+5),(ex-9*s,ey+17)],bamboo,1.2)
        p.poly(bez((ex+13*s,ey+9),(ex+7*s,ey+42),(x+15*s,y-8),(x+6*s,y+5))+
               [(x-7*s,y-4)]+bez((x-7*s,y-4),(x+12*s,y-30),(ex-13*s,ey+24),(ex-9*s,ey+16)),
               paper,skin,1.35)

def grip(p,mat,u,sign):
    x,y=mat(u,.51)
    for i in range(4):
        a=x+sign*(i*2-7); b=y+4*i-8
        p.line(bez((a+sign*13,b-5),(a,b-9),(a-sign*6,b-2),(a-sign*2,b+1)),skin,1.3)
        if p.detail>=4: p.dot(a+sign,b-2,mid,.8)
    p.line(bez((x+sign*13,y-4),(x+sign*17,y-13),(x+sign*7,y-14)),skin,1.3)

def dripping(p,mat,end,lift):
    for i in range(1,20 if p.detail>=4 else 7):
        u=end*(i+.23*sin(i*5))/(20 if p.detail>=4 else 7)
        x,y=mat(u,0)
        bottom=y+lift+71+10*sin(17*i)
        fall=bottom-y
        stop=bottom-12 if i%3 else y+fall*.47
        p.line(bez((x,y+3),(x-1,y+12),(x+1,stop)),water,1)
        if i%3==0:
            p.line([(x+1,stop+5),(x+2,stop+9)],water,.85)
        if p.detail>=3:
            p.line(arc(x+1,bottom-6,1.4,2.4),water,.85)
        if p.detail>=4 and i%2:
            p.line(arc(x+1,bottom,5+i%4,2.2,6,318),water,.9)
    for i in range(1,7):
        x,y=mat(end,i/7)
        p.line([(x,y),(x,y+lift+46+i%3*7)],water,.9)

def screen(p,mat,end,slurry):
    p.poly([mat(0,0),mat(end,0),mat(end,1),mat(0,1)],paper,bamboo,2)
    restricted=end<.99
    for u in np.arange(.02,end-.01,.024 if p.detail>=3 else .057):
        p.line([mat(u,.035),mat(u,.967)],bamboo,.8)
    for v in (.042,.958): p.line([mat(.012,v),mat(end-.012,v)],bamboo,1.1)
    if p.detail>=2:
        for v in (.25,.5,.75):
            p.line([mat(.014,v),mat(end-.014,v)],fiber,.85)
            if p.detail>=4:
                for u in np.arange(.025,end-.023,.048):
                    p.line([mat(u-.003,v-.011),mat(u+.004,v+.014)],ink,.65)
    if slurry:
        # 未完全滤干处以稀疏的纤维、湿边断笔呈现，留下竹丝可见的间隙。
        extent=end-.035
        for v in (.105,.86):
            p.line([mat(u,v+.017*sin(43*u)) for u in np.linspace(.035,extent,42)],fiber,.9)
        if p.detail>=3:
            rng=np.random.default_rng(174)
            for u,v in rng.uniform([.04,.13],[extent-.015,.84],(35 if restricted else 104,2)):
                p.line(bez(mat(u,v),mat(u+.009,v-.013),mat(u+.015,v+.007)),fiber,.75)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    lift=48 if edit else 0
    def mat(u,v):
        x,y=mix(mix(front_left,front_right,u),mix(back_left,back_right,u),v)
        return x,y-lift
    if p.on(1,4): workshop(p)
    if p.on(3,3): artisan(p)
    if p.on(2,3): vat(p)
    if p.on(3,3): arms(p,mat,lift)
    if p.on(3,1):
        end=1 if p.on(3,2) else .43
        if p.on(4,1): dripping(p,mat,end,lift)
        screen(p,mat,end,p.on(4,1))
    if p.on(3,2):
        grip(p,mat,0,-1); grip(p,mat,1,1)
    if p.on(2,4):
        p.poly([(22,475),(833,566),(828,630),(22,578)],paper,bamboo,1.75)
        p.poly([(833,566),(930,323),(930,404),(828,630)],paper,bamboo,1.5)
        for x in (96,198,712):
            y=475+.112*(x-22)
            p.line([(x,y+2),(x,y+75)],mid,1)
        if p.detail>=3:
            p.line([(27,508),(808,596)],bamboo,.9)
    return p.finish()

if __name__=='__main__':
    save(draw)
