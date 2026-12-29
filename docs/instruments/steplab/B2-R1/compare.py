from pathlib import Path
import pcbnew as k, math, sys
from collections import Counter
orig,clean=map(Path,sys.argv[1:3])
def board(path):return k.LoadBoard(str(path/'Pocket.kicad_pcb'))
def xy(v):return (v.x,v.y)
def width(t):return max(t.GetWidth(k.F_Cu),t.GetWidth(k.B_Cu)) if isinstance(t,k.PCB_VIA) else t.GetWidth()
def shapes(b):
 pads=Counter((f.GetReference(),p.GetNumber(),xy(p.GetPosition()),p.GetShape(),xy(p.GetSize()),xy(p.GetDrillSize()),p.GetNetname(),p.GetOrientationDegrees()%180 if p.GetSize().x!=p.GetSize().y else 0) for f in b.GetFootprints() for p in f.Pads())
 routes=Counter((t.GetClass(),xy(t.GetStart()),xy(t.GetEnd()),t.GetNetname(),width(t),t.GetLayer()) for t in b.GetTracks())
 return pads,routes
a,b=board(orig),board(clean)
assert shapes(a)==shapes(b)
print('Pads and routes match',*[sum(d.values()) for d in shapes(b)])
for n in ['Pocket.kicad_sch','Pocket.kicad_pro']:
 assert (orig/n).read_bytes()==(clean/n).read_bytes()
for n in ['Pocket-Edge_Cuts.gm1','Pocket-PTH.drl','Pocket-NPTH.drl']:
 def geom(f):return [l for l in f.read_text().splitlines() if not l.startswith(('%TF.Generation','%TF.Creation','%TF.Project','G04 Created','; DRILL','; #@! TF.Creation','; #@! TF.Generation'))]
 assert geom(orig/'fab'/n)==geom(clean/'fab'/n),n
print('Schematic, project rules, board outline and both drills match')
for f in b.GetFootprints():
 if not f.GetReference().startswith('H'):continue
 c=f.GetPosition()
 z=list(f.Zones())
 assert len(z)==1 and xy(z[0].GetBoundingBox().GetCenter())==xy(c)
 def d(v):return math.hypot(v.x-c.x,v.y-c.y)
 def gap(t):
  x,y=t.GetStart().x-c.x,t.GetStart().y-c.y
  u,v=t.GetEnd().x-t.GetStart().x,t.GetEnd().y-t.GetStart().y
  t0=max(0,min(1,-(x*u+y*v)/(u*u+v*v or 1)))
  return math.hypot(x+t0*u,y+t0*v)-width(t)/2
 nearest=min(min(gap(t) for t in b.GetTracks()),min(d(p.GetPosition())-math.hypot(*xy(p.GetSize()))/2 for p in b.GetPads() if p.GetAttribute()!=k.PAD_ATTRIB_NPTH))
 print(f.GetReference(),'minimum lower bound for tracks, vias and other pads (mm)',round(nearest/1e6,3))
 assert nearest>2700000
