"""承启楼。瓦垄沿半径，木廊栏杆沿同心圆。横移镜头时重投影整座楼。"""
from pencil import *

TILT,FOCAL=.33,622
def camera(shift):
    def project(x,y,z):
        depth,height=y+20,12.7-z
        scale=FOCAL/(depth*cos(TILT)+height*sin(TILT))
        return 480+(x-shift)*scale,300+(height*cos(TILT)-depth*sin(TILT))*scale
    return project


def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,3)
    P=camera(.23 if edit else 0)
    def ring(r,a,h):
        return P(r*sin(a),r*cos(a),h)
    def strip(r,h,s,z,a,b,c=mid,tiles=False):
        angles=np.linspace(a,b,75)
        near=[ring(r,t,h) for t in angles]
        far=[ring(s,t,z) for t in angles]
        p.poly(near+far[::-1],paper,c,1.7)
        if tiles and p.detail>=2:
            count=int(abs(b-a)*max(r,s)*2.05)
            for index,t in enumerate(np.linspace(a,b,count)):
                edge,ridge=ring(r,t,h),ring(s,t,z)
                if min(edge[0],ridge[0])>965 or max(edge[0],ridge[0])< -5:
                    continue
                p.line([edge,mix(edge,ridge,.38),ridge],light,1.2)
                if p.detail>=3 and abs(edge[0]-480)<477:
                    if abs(edge[1]-ridge[1])>18:
                        p.line([ring(r+.025,t+.003,h),ring(r+.41*(s-r),t+.003,h+.41*(z-h))],mid,1.2)
                    p.dot(*edge,mid,.7)
                    if abs(edge[1]-ridge[1])>22:
                        for fraction in (.22,.48,.74):
                            if index%2:
                                fraction+=.075
                            rg,ht=r+fraction*(s-r),h+fraction*(z-h)
                            dt=(b-a)/(count-1)*.72
                            p.line([ring(rg,t,ht),ring(rg,min(t+dt,b),ht)],light,1.2)

    def galleries():
        angles=np.linspace(-1.52,1.52,35)
        for level in range(4):
            z=3.1*level
            strip(20,z,20,z+3.1,-1.54,1.54)
            for a,b in zip(angles,angles[1:]):
                def wall(t,h):
                    return ring(20,t,z+h)
                if p.detail>=2:
                    p.line([wall(a+.018,1.07),wall(a+.018,2.62),wall(b-.018,2.62),wall(b-.018,1.07)],gold,1.2)
                    p.line([wall((a+b)/2,1.07),wall((a+b)/2,2.62)],gold,1.2)
                p.path([wall(a,0),wall(a,3.02)],3.8,paper,red,1.2)
                if p.detail>=3:
                    for t in np.linspace(a,b,5)[1:-1]:
                        p.line([wall(t,.15),wall(t,.84)],mid,1.2)
            for h in (.14,.85,1.,2.88):
                p.line([ring(20,t,z+h) for t in np.linspace(-1.54,1.54,87)],mid,1.3)
        strip(18.9,12.25,22.5,13.9,-1.76,1.76,ink,True)
        p.line([ring(18.88,t,12.09) for t in np.linspace(-1.76,1.76,96)],mid,1.4)

    def inner_ring(radius,eave,front):
        a,b=(pi/2,1.5*pi) if front else (-pi/2,pi/2)
        r=radius
        if not front:
            strip(r-2,eave-2.5,r-2,eave,a,b)
            if p.detail>=2:
                for t in np.linspace(a,b,42):
                    p.line([ring(r-2,t,eave-2.45),ring(r-2,t,eave-.08)],gold,1.2)
        # 先画向远处倾斜的坡，后画近处的坡，脊线与两侧檐相交。
        faces=[(r+1.8,r),(r-2.15,r)] if not front else [(r-2.15,r),(r+1.8,r)]
        # 两圈沿同一半径开巷，按半径调整角宽，使巷口宽度相近。
        axis=pi-.045
        gap=1.05/r
        spans=[(a,axis-gap),(axis+gap,b)] if front else [(a,b)]
        for start,end in spans:
            if front:
                t=end if start==a else start
                for edge,ridge in faces:
                    tip=ring(edge,t,eave)
                    peak=ring(ridge,t,eave+1.34)
                    p.poly([tip,peak,ring(ridge,t,eave+1.13),ring(edge,t,eave-.21)],paper,ink,1.4)
                for radius_at_post in (r-1.65,r+1.35):
                    p.path([ring(radius_at_post,t,eave-2.45),ring(radius_at_post,t,eave)],4,paper,gold,1.3)
                p.line([ring(r-1.65,t,eave-.28),ring(r+1.35,t,eave-.28)],mid,1.4)
            for edge,ridge in faces:
                strip(edge,eave,ridge,eave+1.34,start,end,mid,True)
                p.line([ring(edge,t,eave-.14) for t in np.linspace(start,end,83)],ink,1.4)

    def shrine():
        def q(x,y,z): return P(x,y,z)
        for off in (0,.33):
            p.poly([q(-3.6,-2-off,off),q(-3.6,1,off),q(3.6,1,off),q(3.6,-2-off,off)],paper,mid,1.5)
        p.poly([q(-3.1,-1.3,.35),q(-3.1,-1.3,3.1),q(3.1,-1.3,3.1),q(3.1,-1.3,.35)],paper,gold)
        for x in (-2.9,-1.25,1.25,2.9):
            p.path([q(x,-1.45,.35),q(x,-1.45,3.1)],4.1,paper,red,1.3)
        p.poly([q(-4.2,-2,3.1),q(-3.25,0,5.3),q(3.25,0,5.3),q(4.2,-2,3.1)],paper,ink,1.8)
        p.line([q(-3.55,0,5.55),q(-3.1,0,5.32),q(3.1,0,5.32),q(3.55,0,5.55)],ink,1.7)
        if p.detail>=2:
            for t in np.linspace(-.97,.97,31):
                p.line([q(4.16*t,-2,3.12),q(3.25*t,0,5.25)],mid,1.2)
            for x in (-.9,0,.9):
                p.line([q(x,-1.32,.45),q(x,-1.32,2.5)],red,1.3)
            p.line([q(-1,-1.35,2.55),q(1,-1.35,2.55)],gold,1.4)

    if p.on(1,2):
        galleries()
    if p.on(2,3):
        x,y=ring(19.8,.37,9.31)
        walker(p,x,y,27,.12,paper,red,arm=(x-10,y-14))
        p.poly([(x-15,y-15),(x-4,y-16),(x-5,y-4),(x-16,y-3)],paper,red,1.25)
        p.line([(x-15,y-7),(x-6,y-8)],gold,1.2)
    if p.on(2,2):
        inner_ring(15,6.4,False)
        inner_ring(10.6,4.2,False)
    if p.on(2,1):
        shrine()
    if p.on(2,2):
        inner_ring(10.6,4.2,True)
        inner_ring(15,6.4,True)
    if p.on(3,3):
        for x in np.arange(-2.9,3.1,.34):
            p.path([P(x,-18,9.9),P(x,-18,11.15)],5,paper,gold,1.3)
        p.path([P(-1.12,-18,9.8),P(-1.12,-18,14)],55,paper,ink,2.2)
        p.line([P(-1.10,-18,9.8),P(-1.10,-18,14)],gold,1.2)
        p.path([P(-2.8,-18,11.15),P(3,-18,11.15)],18,paper,mid,1.8)
    return p.finish()


if __name__=='__main__':
    save(draw)
