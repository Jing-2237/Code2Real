"""祈年殿。圆殿用同一中轴放样檐口、檐下枋和放射瓦垄。"""
from pencil import *

AXIS=480
ROOFS=[(192,339,111,254),(160,250,84,178),(127,171,5,70)]


def on_circle(r,y,a,drop=11):
    return AXIS+r*sin(a),y+drop*cos(a)


def hall(p,side):
    for j,(r,y,upper,top) in enumerate(ROOFS):
        if j<2 and not p.on(3,2):
            continue
        foot=[409,277,205][j]
        cyl=.79*r
        angles=np.linspace(-pi/2,pi/2,55)
        rim=[on_circle(cyl,y,a) for a in angles]
        base=[on_circle(cyl,foot,a,6) for a in angles]
        p.poly(rim+base[::-1],paper,red,1.8)
        if p.detail>=2:
            bay_angle=pi/12
            posts=(np.arange(12)-5.5)*bay_angle
            for a,b in zip(posts,posts[1:]):
                u,v=a+.17*(b-a),b-.17*(b-a)
                if j==0 and a<0<b:
                    # 明间单独做门，两层门框都落在正中两根柱的内侧。
                    x1,z1=on_circle(cyl,y,a)
                    x2,_=on_circle(cyl,y,b)
                    p.box(x1+3,z1+18,x2-3,foot+6,paper,red,1.6)
                    p.box(x1+6,z1+22,x2-6,foot+6,paper,mid,1.3)
                    p.line([(x1+8,foot+3),(x2-8,foot+3)],gold,1.2)
                    continue
                def panel(t,h):
                    return mix(on_circle(cyl,y,t),on_circle(cyl,foot,t,6),h)
                p.poly([panel(u,.34),panel(v,.34),panel(v,.92),panel(u,.92)],paper,red,1.2)
                if p.detail>=3 and j==0:
                    for t in np.linspace(u,v,5)[1:-1]:
                        p.line([panel(t,.38),panel(t,.71)],mid,1.2)
                    p.line([panel(u,.71),panel(v,.71)],mid,1.2)
            for a in posts:
                x,z=on_circle(cyl,y,a)
                p.path([(x,z),on_circle(cyl,foot,a,6)],4.4,paper,red,1.3)
                if p.detail>=3:
                    p.line([(x-6,z+6),(x-4,z+10),(x,z+12),(x+4,z+10),(x+6,z+6)],mid,1.3)
            for off in (4,11):
                p.line([on_circle(cyl,y+off,a) for a in angles],gold,1.4)
            if p.detail>=3 and j==0:
                # 横枋按柱间分段，中央枋心和两端折线纹绕圆殿连续排列。
                for a,b in zip(posts,posts[1:]):
                    if abs((a+b)/2)>1.27:
                        continue
                    def beam(t,h):
                        return on_circle(cyl,y+h,a+(b-a)*t)
                    motif=[(.13,7.5),(.22,4.8),(.78,4.8),(.87,7.5),
                           (.78,10.2),(.22,10.2),(.13,7.5)]
                    p.line([beam(t,h) for t,h in motif],sea,1.2)
                    p.line([beam(.37,8),beam(.46,6.5),beam(.54,8.5),beam(.63,7)],gold,1.2)
        def tile(a,s):
            radius=r*(1-s)+upper*s
            height=y+(top-y)*s**1.63
            return on_circle(radius,height,a,11*(1-s)+3*s)
        roof=[tile(-pi/2,s) for s in np.linspace(1,0,20)]
        roof+=[tile(a,0) for a in angles]+[tile(pi/2,s) for s in np.linspace(0,1,20)]
        p.poly(roof,paper,ink,2.1)
        if p.detail>=2:
            detailed=p.detail>=4
            p.line([(x,z+(5.5 if detailed and j==0 else 4)) for x,z in (tile(a,0) for a in angles)],mid,1.5)
            rows=np.linspace(-1.52,1.52,(77,49,35)[j] if detailed else (33 if j==0 else 29))
            for i,a in enumerate(rows):
                c=mid if sin(a)*side<0 else light
                # 圆锥顶和檐角处单线会并合，按实际投影间距收短次瓦垄。
                end=.98
                if (detailed or j==2) and i%2:
                    end=next((s for s in np.linspace(.04,.98,24)
                              if (r*(1-s)+upper*s)*cos(a)*(rows[1]-rows[0])<3.1),.98)
                if not detailed or i%2==0 or end>.05:
                    p.line([tile(a,s) for s in np.linspace(.012,end,16)],c,1.2)
                if detailed and i+1<len(rows):
                    x,z=tile(a,0)
                    nx,nz=tile(rows[i+1],0)
                    pitch=nx-x
                    if pitch>=4.2:
                        p.line(arc(x,z+.4,min(2.4,.25*pitch),1.85,0,180,n=8),mid,1.2)
                        if j==0:
                            mx,mz=(x+nx)/2,(z+nz)/2
                            w=.19*pitch
                            p.line([(mx-w,mz+1.5),(mx,mz+4),(mx+w,mz+1.5)],gold,1.2)
                            rx=x+.25*pitch
                            p.line([(rx-1,z+6.5),(rx-.8,z+8.3),(rx+1,z+8.4)],red,1.2)
            if p.detail>=4:
                for s in (.31,.62):
                    for a in np.linspace(-1.23,1.23,14):
                        p.line([tile(a,s),tile(a+.028,s)],light,1.2)
    p.box(AXIS-12,187,AXIS+12,202,paper,gold)
    for h in (191,195,199):
        p.line([(AXIS-4,h),(AXIS+4,h-1)],mid,1.2)
    p.oval(AXIS,65,11,7,paper,gold)
    p.oval(AXIS,55,6,7,paper,gold)
    p.line([(AXIS,48),(AXIS,35)],gold,1.8)


def terrace(p,level,side):
    radius,y=391-66*level,495-39*level
    angles=np.linspace(-pi/2,pi/2,85)
    def at(a,h):
        return on_circle(radius,y+h,a,23)
    top=[at(a,0) for a in angles]
    p.poly([(AXIS-radius,y),(AXIS,y-20),(AXIS+radius,y)]+[at(a,22) for a in angles[::-1]],paper,mid)
    for h in (0,5,18):
        p.line([at(a,h) for a in angles],mid,1.3)
    if not p.on(4,4):
        return
    stations=np.linspace(-1.53,1.53,31)
    for a,b in zip(stations,stations[1:]):
        if min(abs(a),abs(b))<.25:
            continue
        x,z=at(a,0)
        p.line([(x,z),(x-37*side,z+7),(x-31*side,z+8)],light,1.2)
        p.poly([at(a,-15),at(b,-15),at(b,-5),at(a,-5)],paper,mid,1.2)
        p.box(x-2.2,z-22,x+2.2,z,paper,mid,1.4)
        if p.detail>=3:
            p.oval(x,z-24.1,3.3,3.8,paper,mid,1.2)
            p.line([at(a*.5+b*.5,-12),at(a*.5+b*.5,-8)],gold,1.2)


def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,4)
    side=-1 if edit else 1
    if p.on(1,4):
        for y in (388,392,404):
            p.line([(0,y+3),(193,y),(763,y),(960,y+3)],mid,1.4)
        for x in range(-800,1800,134):
            p.line([(AXIS,390),(x,600)],pale,1.2)
        for y in (441,466,494,530,573):
            p.line([(0,y),(960,y)],light,1.2)
    if p.on(2,3):
        for j in range(3):
            terrace(p,j,side)
        p.poly([(348,555),(412,423),(548,423),(612,555)],paper,mid)
        for i in range(18 if p.detail>=2 else 1):
            y=423+7.6*i
            p.line([(412-3.68*i,y),(548+3.68*i,y)],mid,1.25)
        # 中心御路占一个梯段宽，两侧石级向南放宽。
        p.poly([(462,423),(498,423),(516,555),(444,555)],paper,mid,1.4)
        if p.detail>=3:
            for i in range(7):
                y=436+15*i
                p.line(bez((474,y),(491,y-9),(486,y+6),(479,y+7)),light,1.2)
    if p.on(3,1):
        hall(p,side)
    return p.finish()


if __name__=='__main__':
    save(draw)
