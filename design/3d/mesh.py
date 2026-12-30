import os
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator,CubicSpline
def pc(Z,x,y):
    q=np.linspace(x[0],x[-1],400); return np.interp(Z,q,PchipInterpolator(x,y)(q)).astype(np.float32)
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b+(a-b)*h+k*h*(1-h)
def smin(a,b,k): return -smax(-a,-b,k)
def grid(x0,x1,y0,y1,z0,z1,s):
    a=[np.arange(l,h,s,dtype=np.float32) for l,h in((x0,x1),(y0,y1),(z0,z1))]
    return np.meshgrid(*a,indexing='ij'),(x0,y0,z0)
def cone(X,Y,Z,pts):
    pts=sorted([(p[2],p[0],p[1],r) for p,r in pts]); z=[p[0] for p in pts]
    cx=pc(Z,z,[p[1] for p in pts]);cy=pc(Z,z,[p[2] for p in pts]);r=pc(Z,z,[p[3] for p in pts])
    k=np.sqrt(np.clip((Z-z[0]+.0)/.16,0,1))
    d=(np.sqrt((X-cx)**2+((Y-cy)/1.45)**2)-r*k-.0)*.9
    return np.maximum(d,np.maximum(z[0]-Z,Z-z[-1]))
def molar(X,Y,Z,crown_only=False):
    prof=pc(Z,[-.4,0,.5,.95,1.4],[.80,.87,1.06,.95,.62])
    n=2.7
    rho=(np.abs(X/1.08)**n+np.abs(Y/.98)**n)**(1/n)
    # buccal / lingual / mesial developmental grooves
    th=np.arctan2(Y,X)
    g=.055*np.exp(-((np.abs(th)-np.pi/2)/.16)**2)*np.clip((Z-.15)/.5,0,1)
    side=(rho-prof+g)*.9
    c=[(.54,.47,1.16),(-.52,.49,1.13),(.52,-.47,1.19),(-.50,-.46,1.15),(-.86,.02,1.0)]
    h=None
    for x,y,H in c:
        p=H-.62*((X-x)**2+(Y-y)**2)-.10*np.sqrt((X-x)**2+(Y-y)**2+.02)
        h=p if h is None else smax(h,p,.035)
    top=(Z-h)*.8
    cr=smax(side,top,.20)
    cr=smax(cr,-(Z+.12+.10*np.cos(2*th)),.10) if crown_only else smax(cr,-(Z+.25),.15)
    if crown_only: return cr
    r1=cone(X,Y,Z,[((.42,0,.05),.44),((.60,0,-.7),.33),((.62,0,-1.35),.22),((.46,0,-1.95),.07)])
    r2=cone(X,Y,Z,[((-.42,0,.05),.44),((-.62,0,-.7),.31),((-.72,0,-1.3),.20),((-.66,0,-1.82),.07)])
    return smin(cr,smin(r1,r2,.16),.14)
def incisor(X,Y,Z):
    w=pc(Z,[-.3,0,.4,1.0,1.8],[.50,.56,.70,.80,.78]); t=pc(Z,[-.3,0,.4,1.0,1.75],[.50,.52,.46,.28,.10])
    yc=pc(Z,[-.3,0,.6,1.75],[0,.03,.08,-.10])
    lo=np.where(Y<yc,1.0,1.0)
    rho=(np.abs(X/w)**2.8+np.abs((Y-yc)/t)**2.2)**(1/2.6)
    s=(rho-1)*np.minimum(w,t)
    top=Z-(1.72-.05*X*X-.012*np.cos(X*9))
    b=smax(s,top,.09)
    b=smax(b,-(Z+.25),.1)
    r=cone(X,Y,Z,[((0,0,.0),.46),((0,.02,-.8),.32),((.03,.05,-1.7),.07)])
    return smin(b,r,.12)
P=os.path.dirname(os.path.abspath(__file__))
def save(name,f,o,s,sm=1.0):
    f=gaussian_filter(f,sm); v,t,_,_=marching_cubes(f,0,spacing=(s,)*3)
    v=v+np.array(o); np.savez(os.path.join(P,f'{name}.npz'),v=v.astype('f4'),t=t[:,::-1].astype('i4')); print(name,len(v),v.min(0),v.max(0))
if __name__=='__main__':
    s=.014
    (X,Y,Z),o=grid(-1.4,1.4,-1.3,1.3,-2.2,1.45,s)
    M=molar(X,Y,Z); save('molar',M,o,s)
    # cutaway: remove front quarter Y<0 ; layers
    cut=-(Y+.02)
    CR=molar(X,Y,Z,True)
    dent=smax(M+.17*np.clip((Z+.10)/.35,0,1)+.006,cut,.012)
    enam=smax(smax(CR,-(M+.17*np.clip((Z+.10)/.35,0,1)),.01),cut,.012)
    save('dentin',dent,o,s,.7); save('enamel',enam,o,s,.7)
    p=smax(((np.abs(X/.50)**2.4+np.abs(Y/.42)**2.4+np.abs((Z-.22)/.24)**2.4)**(1/2.4)-1)*.24,-9,.01)
    for sx in(.36,-.36): p=smin(p,cone(X,Y,Z,[((sx,0,.38),.12),((sx*1.05,0,.52),.03)]),.10)
    p=smin(p,cone(X,Y,Z,[((.36,0,.1),.13),((.60,0,-.7),.075),((.62,0,-1.35),.05),((.47,0,-1.88),.02)]),.10)
    p=smin(p,cone(X,Y,Z,[((-.36,0,.1),.13),((-.62,0,-.7),.07),((-.72,0,-1.3),.045),((-.66,0,-1.75),.02)]),.10)
    save('pulp',p,o,s,.5)
    # crown shell for implant
    hollow=(np.sqrt(X**2+Y**2)-.42)
    save('crown',smax(CR,-smax(hollow,Z-.5,.05),.03),o,s)
    (X,Y,Z),o=grid(-1.1,1.1,-.9,.9,-2.0,2.0,s)
    I=incisor(X,Y,Z)
    prep=smax(I,-(Y+np.interp(Z,[-.1,.1,.5,1.0,1.8],[.60,.50,.40,.23,.17])),.03)
    prep=smax(prep,Z-1.62,.04)
    save('incisor',I,o,s); save('prep',prep,o,s)
    I2=I+.0
    ven=smax(smax(I2,-(I2+.075),.02),smax(Y-.0,-(Z-.06-.25*X*X),.03),.03)
    save('veneer',ven,o,s,.6)

    (X,Y,Z),o=grid(-.75,.75,-.75,.75,-2.2,1.1,.011)
    R=np.sqrt(X*X+Y*Y); th=np.arctan2(Y,X)
    core=pc(Z,[-2.1,-1.9,-1.2,-.1,1.2],[.20,.27,.36,.41,.42]); ph=((Z*7.0-th/(2*np.pi))%1.0)
    tr=np.clip(1-np.abs(ph-.5)*2.6,0,1); tr=.085*smin(tr,.75,.15)*np.clip((-.22-Z)/.15,0,1)*np.clip((Z+2.12)/.25,0,1)
    fx=smax(smax((R-core-tr)*.8,Z-0,.03),-(Z+2.05),.12)
    fx=smax(fx,-np.maximum(R-.2,-(Z+.3)),.02)
    save('fixture',fx,o,.011,.8)
    ab=pc(Z,[0,.12,.30,.36,.95],[.40,.46,.50,.33,.24]); a=smax(smax(R-ab,Z-.95,.03),-(Z-.02),.02)
    a=np.minimum(a,np.maximum(R-.19,np.abs(Z+.12)-.16)); a=smax(a,-np.maximum(R-.09,.75-Z),.01)
    save('abutment',a,o,.011,.8)
