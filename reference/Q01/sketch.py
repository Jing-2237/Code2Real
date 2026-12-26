"""应县木塔。每道檐按可见八角面放样，首层的一圈副阶单独起檐。"""
from pencil import *

AXIS=296
# 檐高、外挑半径、上一段坡脚至坡顶的高度
EAVES=[(702,250,52),(625,224,51),(500,210,42),(404,196,40),(310,180,38),(216,163,76)]
X=(-.99,-.68,.12,.84,.99)
DEPTH=(.12,.73,1,.54,.06)


def edge(y,r):
    # 近处转角高于两侧，仰视角随标高增大。
    return [(AXIS+r*x,y-(780-y)*z*.047) for x,z in zip(X,DEPTH)]


def brackets(p,x,y,span,c,tiers):
    # 自栌斗向上逐跳加宽。每跳的拱臂在外端起升，中央露出横向构件端面。
    foot=y+5*tiers+5
    p.poly([(x-3,foot-3),(x+3,foot-3),(x+2,foot),(x-2,foot)],paper,c,1.2)
    for k in range(tiers):
        top=foot-6-5*k
        arm=span*(k+1)/tiers
        p.poly([(x-arm,top),(x-arm*.55,top),(x-arm*.4,top+2),
                (x+arm*.4,top+2),(x+arm*.55,top),(x+arm,top),
                (x+arm*.85,top+2),(x+arm*.4,top+4),(x-arm*.4,top+4),
                (x-arm*.85,top+2)],paper,c,1.2)
        p.box(x-1.7,top-.8,x+1.7,top+2.3,paper,mid,1.2)


def gallery(p,j,face,top,bottom):
    a,b=top[face:face+2]
    u,v=bottom[face:face+2]
    p.poly([a,b,v,u],paper,mid)
    c=red if face in (1,2) else gold
    if p.detail>=2:
        bays=max(1,round(abs(b[0]-a[0])/35))
        for k in range(bays):
            l,r=(k+.13)/bays,(k+.87)/bays
            def panel(t,h):
                return mix(mix(a,b,t),mix(u,v,t),h)
            if j==1:
                # 底层上檐与副阶屋脊夹着短木架，不在这里开设楼窗。
                if p.detail>=3:
                    p.line([panel(l,.72),panel((l+r)*.5,.26),panel(r,.72)],gold,1.35)
                    p.line([panel(l,.74),panel(r,.74)],mid,1.25)
                continue
            if j==0:
                # 副阶是开敞回廊，后排门扇和前柱之间留出通道。
                if face in (1,2):
                    for t in (l+.02,r-.02):
                        p.line([panel(t,.31),panel(t,.89)],gold,1.2)
                    p.line([panel(l,.31),panel(r,.31)],gold,1.3)
                    p.line([panel(l,.89),panel(r,.89)],light,1.2)
                continue
            h=.68
            p.poly([panel(l,.29),panel(r,.29),panel(r,h),panel(l,h)],paper,c,1.2)
            if p.detail>=3:
                for t in np.linspace(l,r,5)[1:-1]:
                    p.line([panel(t,.31),panel(t,h)],c,1.2)
                p.line([panel(l,.47),panel(r,.47)],c,1.2)
        for t in np.linspace(0,1,bays+1):
            m,n=mix(a,b,t),mix(u,v,t)
            p.path([m,n],4.4,paper,c,1.4)
            if p.detail>=4 and j<=3:
                tiers=3 if j<2 and face in (1,2) else 2
                brackets(p,*m,min(13,abs(b[0]-a[0])/bays*.34),c,tiers)
        if j==0 and face==1:
            # 后退的门框和门槛位于前排柱子之后。
            left,right=.67,.96
            for t in (left,right):
                m,n=mix(a,b,t),mix(u,v,t)
                p.line([mix(m,n,.24),mix(m,n,.89)],red,1.65)
            p.line([mix(mix(a,b,t),mix(u,v,t),.24) for t in (left,right)],gold,1.65)
        if j==0 and face in (1,2):
            p.line([mix(a,u,.91),mix(b,v,.91)],mid,1.4)
        if j>=2:
            for h in (.72,.85,.98):
                p.line([mix(a,u,h),mix(b,v,h)],gold,1.5)
            if p.detail>=3:
                for t in np.linspace(0,1,bays*3+1):
                    m,n=mix(a,b,t),mix(u,v,t)
                    p.line([mix(m,n,.72),n],gold,1.2)


def roof(p,j,face):
    y,r,h=EAVES[j]
    a,b=edge(y,r)[face:face+2]
    u,v=edge(y-h,r*(.14 if j==5 else .70))[face:face+2]
    def at(t,s):
        # t 沿檐，从瓦当往上走 s。两端的翼角与瓦垄一起起翘。
        base=mix(a,b,t)
        ridge=mix(u,v,t)
        x,z=mix(base,ridge,s)
        return x,z-9*(2*t-1)**4*(1-s)+8*sin(pi*s)*(1-.55*abs(2*t-1))
    ts=np.linspace(0,1,25)
    rim=[at(t,0) for t in ts]
    if p.detail>=4 and j<3 and face in (1,2):
        # 椽头走自己的间距。翼角处数根椽尾向角梁收拢，椽头沿两边檐口展开。
        count=max(4,round(abs(b[0]-a[0])/12))
        corner=1 if face==1 else 0
        for t in (np.arange(count)+.5)/count:
            x,z=at(t,0)
            spread=max(0,1-abs(t-corner)/.32)
            tail_t=t+(corner-t)*spread*.92
            tail_x,tail_z=at(tail_t,0)
            tail=(tail_x+(AXIS-tail_x)*.022,tail_z+10+j*.5)
            p.line([tail,(x,z+3)],mid,1.45)
            p.line([(x-1.6,z+3),(x-1.1,z+5),(x+1.5,z+4.7)],gold,1.25)
    p.poly(rim+[at(1,1),at(0,1)],paper,ink,2)
    if p.detail<2:
        return
    p.line([(x,z+4) for x,z in rim],mid,1.4)
    if p.detail<3:
        return
    tiles=max(2,round(abs(b[0]-a[0])/(8.5 if j<3 else 9)))
    for t in np.linspace(.025,.975,tiles):
        x,z=at(t,0)
        p.line([at(t,s) for s in np.linspace(.03,.96,8)],mid if face in (1,3) else light,1.2)
        if p.detail>=4 and j<4:
            p.line(arc(x,z+1,1.9,1.5,0,180,n=6),gold,1.2)
    p.line([at(0,s) for s in np.linspace(0,1,9)],ink,1.7)


def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4,True)
    if p.on(1,4):
        p.line([(0,685),(100,689),(442,683),(600,679)],mid)
        p.line([(0,692),(100,696),(442,690),(600,686)],mid)
        for x in range(-670,1190,120):
            p.line([(294,727),(x,960)],pale,1.2)
        for y in (760,790,833,892,957):
            p.line([(0,y+3),(600,y-4)],light,1.2)
        p.line([(38,797),(234,822),(594,840),(517,810)],light,1.4)
    if p.on(2,3):
        top=edge(774,227)
        low=edge(799,230)
        p.poly(top+low[::-1],paper,mid,1.8)
        for t in (.22,.82):
            p.line([mix(a,b,t) for a,b in zip(top,low)],mid,1.3)
        p.poly([(244,775),(344,774),(362,809),(227,810)],paper,ink)
        for k in range(1,7):
            p.line([(244-k*2.6,775+k*5),(344+k*2.7,774+k*5)],mid,1.3)
    for j,(y,r,_) in enumerate(EAVES):
        if not p.on(2 if j<2 else 3,1 if j<2 else 2 if j==2 else 3):
            continue
        foot=774 if j==0 else EAVES[j-1][0]-EAVES[j-1][2]+8
        top,bottom=edge(y+5,r*.79),edge(foot,r*.80)
        faces=[1,2] if p.s=='D' and p.r==1 else [0,3,1,2]
        for i in faces:
            gallery(p,j,i,top,bottom)
        if j or p.detail>1:
            if p.detail>=2:
                # 角梁从边柱的柱头挑向翼角，梁头嵌进起翘的檐口。
                rim=edge(y,r)
                for face,corner in ((0,0),(3,4)):
                    if face in faces:
                        x,z=top[corner]
                        tip_x,tip_z=rim[corner]
                        p.path([(x,z+7),(tip_x,tip_z-7)],4.6,paper,mid,1.3)
            for i in faces:
                roof(p,j,i)
    if p.on(3,3):
        p.path([(AXIS,136),(AXIS,65)],4.5,paper,ink)
        for k in range(7):
            p.oval(AXIS,130-7*k,16-k*1.5,2.4,paper,gold,1.3)
        p.oval(AXIS,73,3.2,6,paper,ink)
        for side in (-1,1):
            p.line([(AXIS+side*3,85),(AXIS+side*73,165)],light,1.2)
    if p.on(4,4):
        for x,y,h,s in [(247,857,69,1),(318,878,74,-1)][:1 if edit else 2]:
            p.line([(x-6,y),(x+45,y+8),(x+69,y+10)],light,1.2)
            walker(p,x,y,h,s,paper,red)
    return p.finish()


if __name__=='__main__':
    save(draw)
