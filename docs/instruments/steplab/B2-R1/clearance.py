import re,math,sys
from pathlib import Path
def dist(h,a,b):
 x,y=a[0]-h[0],a[1]-h[1]
 u,v=b[0]-a[0],b[1]-a[1]
 t=max(0,min(1,-(x*u+y*v)/(u*u+v*v or 1)))
 return math.hypot(x+t*u,y+t*v)
for base in sys.argv[1:]:
 def data(name):return (Path(base)/('Pocket-'+name)).read_text()
 holes=[(float(x),float(y)) for x,y in re.findall(r'X([\d.]+)Y([-\d.]+)',data('NPTH.drl'))]
 for name in ['F_Cu.gtl','B_Cu.gbl']:
  s=data(name)
  mins=[]
  for h in holes:
   regions=re.findall('G36\\*(.*?)G37\\*',s,re.S)
   best=1e9
   for region in regions:
    pts=[(int(x)/1e6,int(y)/1e6) for x,y in re.findall('X(-?\\d+)Y(-?\\d+)D0[12]',region)]
    assert len(pts)>2
    edges=list(zip(pts,pts[1:]+pts[:1]))
    assert sum((a[1]>h[1])!=(b[1]>h[1]) and h[0]<a[0]+(h[1]-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a,b in edges)%2==0
    best=min(best,min(dist(h,a,b) for a,b in edges))
   mins.append(round(best,4))
  print(base,name,mins)
