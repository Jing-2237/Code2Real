"""悉尼港。先画远桥，后画壳顶。每片屋顶由前缘、背缘和底部扇开的肋线确定。"""
from pencil import *

# 左脚、拱顶、右脚以屏幕坐标定位，同组壳顶从远到近相互遮挡。
roofs=[
    ((115,331),(128,258),(249,330)), ((163,329),(247,217),(309,331)),
    ((226,331),(354,174),(369,328)), ((298,326),(427,151),(441,326)),
    ((377,328),(484,200),(510,328)), ((462,328),(554,236),(581,328)),
    ((513,333),(597,269),(634,332)), ((147,332),(124,294),(217,331))]

def bridge(p):
    for x,w,h in [(13,44,27),(60,62,34),(130,35,19),(213,71,24),(548,34,28),
                   (642,43,42),(693,33,32),(773,72,35),(872,56,24),(931,36,18)]:
        p.poly([(x,328),(x,317-h),(x+w,316-h),(x+w,328)],paper,light,.85)
    def arch(u,h=0,back=False):
        dx=11 if back else 0
        return 259+633*u+dx,277-(167+h)*4*u*(1-u)-dx*.34
    ts=np.linspace(0,1,29)
    for back in ([True,False] if p.detail>=3 else [False]):
        c=light if back else mid
        for h in (0,22):
            p.line([arch(u,h,back) for u in ts],c,1.35 if not back else .8)
        if p.detail>=2 and not back:
            for j,(a,b) in enumerate(zip(ts,ts[1:])):
                p.line([arch(a,0),arch(b,22),arch(b,0)],mid,.9)
                if j%2==0:
                    x,y=arch(a)
                    p.line([(x,y),(x,271)],mid,.8)
                if p.detail>=3 and j%2:
                    p.line([arch(a,22),arch(a,22,True)],light,.65)
    p.poly([(-4,276),(960,265),(960,273),(-4,285)],paper,mid,1.3)
    for x in (253,895):
        p.poly([(x-22,320),(x-15,234),(x+15,233),(x+22,317)],paper,mid,1.4)
        p.poly([(x-17,233),(x-16,227),(x+15,226),(x+17,233)],paper,mid,1)
        if p.detail>=3:
            for j in range(4):
                p.line([(x-14,247+12*j),(x+14,246+12*j)],light,.7)

def podium(p):
    p.poly([(105,317),(570,310),(638,324),(608,349),(100,351)],paper,mid,1.8)
    p.poly([(148,285),(420,263),(580,301),(605,324),(143,333)],paper,mid,1.1)
    if p.detail>=2:
        for x in range(148,603,9):
            p.line([(x,308),(x-5,330)],light,.8)
    p.poly([(85,345),(626,337),(645,347),(616,357),(82,362)],paper,gold,1.5)
    if p.detail>=3:
        for j in (0,1,2):
            p.line([(89,349+j*3),(621,340+j*3)],gold,.72)

def foyers(p):
    for a,b in [(153,213),(236,309),(328,369),(390,452),(472,513),(538,583)]:
        top=331
        p.poly([(a,top),(b,top-2),(b+4,top+7),(a-3,top+8)],paper,mid,.9)
        if p.detail>=3:
            for x in range(a+4,b,9):
                p.line([(x,top),(x-3,top+7)],light,.75)

def shell(p,foot,tip,heel):
    x,y=foot
    X,Y=tip
    w=heel[0]-x
    leading=bez(foot,(x+.03*w,mix(foot,tip,.47)[1]),(X-.24*w,Y+4),tip)
    trailing=bez(tip,(X-3,Y+22),(heel[0]-3,heel[1]-24),heel)
    p.poly(leading+trailing,paper,ink,1.8)
    if p.detail>=2:
        root=(x+w*.48,y-.5)
        p.line(bez(root,(X-w*.13,Y+(y-Y)*.39),tip),mid,1.15)
        if p.detail>=4:
            # 远观只取宽肋分区；肋缝向拱脚收束，无单块砖格。
            for i in (9,15,21):
                a=leading[i]
                p.line(bez(root,(a[0]+6,mix(a,root,.56)[1]),a),light,.75)
            for i in (9,17):
                b=trailing[i]
                p.line(bez(root,(b[0]-10,mix(b,root,.37)[1]),b),mid,.7)

def water(p):
    p.line([(0,369),(203,363),(643,356),(960,348)],sea,1.3)
    p.ripple(0,375,953,224,65 if p.detail<4 else 155,70,sea)
    if p.detail>=3:
        for x in range(122,622,41):
            for j in range(5):
                y=377+j*8+3*sin(x)
                p.line([(x+5*sin(j),y),(x+16+j*2,y-1)],light,.8)

def launch(p,reverse):
    sign=-1 if reverse else 1
    def at(x,z):
        return 637+sign*x,476-.18*sign*x+z
    for k in (-1,1):
        spread=29 if k==1 else 18
        wake=bez(at(-46,k*2),at(-103,k*1),at(-189,k*9),at(-290,k*spread))
        p.line(wake,sea,1.25)
        if p.detail>=4:
            for j in range(12):
                a=-54-18*j
                b=k*(2+.075*abs(a))
                p.line(bez(at(a,b),at(a-6,b+k*2.4),at(a-13,b+k*1.5)),sea,.76)
    p.poly([at(-29,-13),at(-15,-34),at(12,-35),at(30,-13)],paper,mid,1.4)
    if p.detail>=2:
        for a in (-13,3):
            p.poly([at(a,-29),at(a+9,-29),at(a+14,-17),at(a-4,-17)],None,sea,1)
    hull=bez(at(-48,-17),at(-13,-9),at(39,-13),at(62,-23))
    p.poly(hull+[at(47,-1),at(27,4),at(-40,5),at(-48,0)],paper,red,1.8)
    if p.detail>=3:
        p.line(bez(at(-44,-8),at(10,0),at(51,-11)),gold,.9)
        p.line([at(-45,-17),at(-47,-23),at(-31,-23)],mid,.85)

def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    if p.on(1,3):
        bridge(p)
    if p.on(2,2):
        podium(p)
    if p.on(2,1):
        for i,s in enumerate(roofs):
            if p.on(2,2) or i in (2,3,4):
                shell(p,*s)
    if p.on(2,2):
        foyers(p)
    if p.on(3,4):
        water(p)
    if p.on(4,4):
        launch(p,edit)
    return p.finish()

if __name__=='__main__':
    save(draw)
