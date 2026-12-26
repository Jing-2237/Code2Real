"""罗马万神殿。球内相机朝北仰视。光斑由穿过天窗的平行光线与穹面的交线得到。"""
from pencil import *

TILT,FOCAL,SUN=radians(64),524,radians(24.5)
RINGS=(3,18,32,45,56,65)
APERTURE=.18
LIP=(1-APERTURE**2)**.5

def camera(yaw):
    def project(point):
        x,y,z=point
        y,z=y+.19,z+.92
        side,depth=x*cos(yaw)-y*sin(yaw),x*sin(yaw)+y*cos(yaw)
        scale=FOCAL/(depth*cos(TILT)+z*sin(TILT))
        return 480+side*scale,300+(depth*sin(TILT)-z*cos(TILT))*scale
    return project


def sphere(column,lat,r=1):
    a,h=column*pi/14,radians(lat)
    return r*cos(h)*sin(a),r*cos(h)*cos(a),r*sin(h)


def illuminated(point):
    x,y,z=point
    return x*x+(y-(LIP-z)*cos(SUN)/sin(SUN))**2 < APERTURE**2


def draw(edit=False,strategy=None,round_no=None):
    p=Sheet(strategy,round_no,3)
    project=camera(radians(17 if edit else -6))
    def trace(points,color,weight=1.3,role=0):
        # 把轮廓在入光和出光处断开。部分折边在照亮的一侧只留几笔。
        run=[]
        old=None
        for i,pt in enumerate(points):
            lit=illuminated(pt)
            style=(gold if role==0 else light) if lit else color
            if lit and (role==2 or (role==1 and (i//3)%2)):
                style=None
            screen=project(pt)
            if style!=old:
                if old and run:
                    p.line(run+[screen],old,weight)
                run=[screen]
                old=style
            else:
                run.append(screen)
        if old:
            p.line(run,old,weight)

    def coffer(col,low,high):
        def ring(t,r):
            coords=[(t,t),(1-t,t),(1-t,1-t),(t,1-t)]
            def sample(u,v):
                return sphere(col+u,low+(high-low)*v,r)
            for k,(a,b) in enumerate(zip(coords,coords[1:]+coords[:1])):
                line=[sample(*mix(a,b,i)) for i in np.linspace(0,1,12)]
                yield line, k
        depths=[(.070,1,mid)]
        if p.detail>=2:
            depths.append((.136,1.011,light))
        if p.detail>=3:
            depths.extend([(.192,1.029,mid),(.269,1.039,light)])
        last=None
        for depth,(margin,r,color) in enumerate(depths):
            corners=[]
            for edge,k in ring(margin,r):
                corners.append(edge[0])
                trace(edge,color,1.45 if depth==0 else 1.2,0 if depth==0 else 1 if depth==2 else 2)
            if last and p.detail>=3 and depth==2:
                for a,b in zip(last,corners):
                    trace([mix(a,b,t) for t in np.linspace(0,1,5)],mid,1.2,1)
            last=corners

    if p.on(2,1):
        for row,(bottom,top) in enumerate(zip(RINGS,RINGS[1:])):
            for col in range(-14,14):
                if p.s=='D' and p.r<3:
                    if col not in range(-2,2) or row<1 or (p.r==1 and row>2):
                        continue
                # 略过投影范围以外的格室。四个角和中心在同侧才剔除。
                pts=[project(sphere(col+u,bottom+(top-bottom)*v)) for u,v in [(0,0),(1,0),(1,1),(0,1),(.5,.5)]]
                if max(q[0] for q in pts)<-10 or min(q[0] for q in pts)>970 or max(q[1] for q in pts)<-10 or min(q[1] for q in pts)>610:
                    continue
                coffer(col,bottom,top)
        # 取天窗口边的一圈光线，求与单位球靠北侧的交点。
        boundary=[]
        for x,y in arc(0,0,APERTURE,APERTURE,n=120):
            b=y*cos(SUN)-LIP*sin(SUN)
            distance=-2*b
            boundary.append(project((x,y+distance*cos(SUN),LIP-distance*sin(SUN))))
        for start,stop in [(0,33),(35,59),(61,96),(98,120)]:
            p.line(boundary[start:stop+1],gold,1.5)
    if p.on(1,2):
        for radius,z,c in ((.222,.975,mid),(.196,.981,light),(APERTURE,LIP,ink),(.17,1.013,sea)):
            points=[project((x,y,z)) for x,y in arc(0,0,radius,radius,n=100)]
            p.poly(points,paper,c,1.6)
    if p.on(3,3):
        for h,r in ((3.2,1),(2.4,.988),(1.3,.986),(.7,.975),(-.2,.974),(-1.1,.988),(-2,.999)):
            p.line([project(sphere(col,h,r)) for col in np.linspace(-8.4,8.4,133)],mid,1.4)
        if p.detail>=3:
            for col in np.linspace(-6.9,6.9,67):
                p.line([project(sphere(col,2.25,.986)),project(sphere(col,1.4,.986))],light,1.2)
    return p.finish()


if __name__=='__main__':
    save(draw)
