"""Shared vector illustrations for the web reader and print companion."""
import math
from html import escape
blue,orange,teal,ink='#155fa2','#b54b08','#007462','#17344b'
def figures():
 figs=[]
 def add(title,unit,xlabel,xt,yt,curves,caption,marks=()):
  figs.append((title,unit,xlabel,xt,yt,curves,caption,marks))
 def line(x,y):return list(zip(x,y))
 def stair(points):
  return [p for i,(x,y) in enumerate(points) for p in ([(x,points[i-1][1]),(x,y)] if i else [(x,y)])]
 add('01   When does the counter advance?','ticks','elapsed ms',[0,500,1000,1500,2000],[0,1,2],[('1 s interval',stair([(0,0),(1000,1),(2000,2)]))],'The counter stays flat between events while loop keeps running. Replace 1000 with 250. Where should the fourth rise occur? At 1000 ms, assuming no late passes.')
 add('02   Which end detects gentler motion?','mg','knob position (%)',[0,25,50,75,100],[20,115,210,305,400],[('limit',[(0,400),(25,305),(50,210),(75,115),(100,20)])],'The electrical position rises while the threshold falls. Half travel gives 210 mg. At which end would an isolated 65 mg excursion meet the height test?')
 add('03   Width and repetition are different','D3','elapsed ms',[980,1000,1020,1040,1060,1080],[0,1],[('40 ms',stair([(980,0),(1000,1),(1040,0),(1080,0)])),('80 ms',stair([(980,0),(1000,1),(1080,0)]))],'Both pulses start at 1000 ms. Only the falling edge moves. These are ideal electrical commands. The active buzzer generates its own acoustic oscillation.')
 add('04   Why does the display trail the knob?','mg','elapsed ms',[0,150,300,450,600],[100,200,300,400],[('input limit',[(0,400),(600,100)]),('display',stair([(0,400),(150,325),(300,250),(450,175),(600,100)]))],'Assume the knob moves smoothly and a refresh occurs every 150 ms. At 250 ms the input is 275 mg while the display still shows 325. Real I2C transfers add time.')
 theta=range(0,91,3)
 add('05   Rotate a stationary sensor','counts','tilt angle (degrees)',[0,15,30,45,60,75,90],[0,64,128,192,256],[('X',[(x,256*math.sin(math.radians(x))) for x in theta]),('Z',[(x,256*math.cos(math.radians(x))) for x in theta]),('magnitude',[(0,256),(90,256)])],'Ideal static orientations with Y zero. At 45 degrees both components are about 181 counts. Squaring, adding and taking the square root recovers about 256.')
 b=64000;v=[];a=[];r=[]
 for i in range(301):
  m=1200 if 50<=i<175 else 1000
  b+=m-b//64;v.append((i/50,m-1000));a.append((i/50,b//64-1000));r.append((i/50,m-b//64))
 add('06   Where did the motion go?','mg','elapsed s',list(range(7)),[-200,-100,0,100,200],[('input - 1 g',v),('baseline - 1 g',a),('motion',r)],'The input jumps at 1 s. The baseline rises gradually. At 3.5 s the input returns to 1 g while the baseline is still high. That explains the negative residual.')
 trace=[0,20,55,110,90,41,40,0,0,120,0,0,65,0,0,0,0,0,0,0,0,0,0,80,55,40,0]
 add('07   Why reject the tallest peak?','mg','elapsed ms',[0,100,200,300,400,520],[0,40,80,120],[('motion',line(range(0,521,20),trace)),('limit',[(0,80),(520,80)]),('reset',[(0,40),(520,40)])],'Program 07 replay at 80 mg. Circles mark acceptance at 120 and 500 ms. The 120 mg peak finishes at 200 ms, just 80 ms after the first acceptance. Try 60 mg in the replay.',[(120,40),(500,40)])
 add('08   Why beep at a negative reading?','mg','elapsed ms',[0,20,40,60,80,100,120,140,160],[-80,0,40,80,120],[('motion',line(range(0,161,20),[0,31,77,122,59,-4,-65,-33,-2])),('limit',[(0,80),(160,80)]),('reset',[(0,40),(160,40)])],'The held peak is 122 mg at 60 ms. At 80 ms the signal is still above 40. The circled sample at 100 ms completes the excursion. A nominal chirp runs to 140 ms.',[(100,-4)])
 add('09   Which contact starts the timer?','pressed','elapsed ms',[599,604,614,624,629,634],[0,1],[('raw',stair([(599,0),(600,1),(601,0),(602,1),(603,0),(604,1),(634,1)])),('confirmed',stair([(599,0),(629,1),(634,1)]))],'Here 1 means pressed after converting the active-low input. The last bounce ends at 604 ms. Add 25 ms. The confirmed press at 629 ms starts Program 09.',[(629,1)])
 add('10   Which interval owns each step?','steps','elapsed ms',[0,500,1000,1500,2000,2500,3000],[0,1,2],[('total',stair([(0,0),(520,1),(2020,2),(3001,2)])),('current lap',stair([(0,0),(520,1),(1500,0),(2020,1),(3001,1)]))],'Desktop trial. The first peak at 500 ms counts on descent at 520. MARK resets only the part at 1500. After 2020 the total is two and the current part is one. STOP occurs at 3001 ms.')
 add('Carrier   Same ADC reading, different limit','mg','raw CH32X035 code',[0,1000,2000,3000,4095],[20,100,200,300,400],[('B2-R1',[(0,400),(238,400),(2619,20),(4095,20)]),('Run 1',[(0,400),(4095,20)])],'Ideal endpoint scaling. At raw 2243 the two firmware paths give 80 and 192 mg after rounding. Compare limits in mg, and keep the board identity in your notes.',[(2243,80),(2243,192)])
 add('Walk   Can one count hide two mistakes?','count','threshold (mg)',[20,50,100,150,200,300,400],[0,100,200],[('39 trials',[(x,200 if x<=40 else 100 if x<=150 else 0) for x in range(20,401,10)])],'Only the dots were tested. The 100-count plateau spans 50 through 150 mg on the synthetic walk. A correct total alone cannot rule out one miss paired with one extra event.',[(x,200 if x<=40 else 100 if x<=150 else 0) for x in range(20,401,10)])
 add('Journal   What happens on save nine?','slot','completed report ID',list(range(1,11)),[0,1,2,3,4,5,6,7],[('ID modulo 8',[(i,i%8) for i in range(1,11)])],'Each point is a discrete write. ID 8 goes into slot 0 and ID 9 overwrites ID 1 in slot 1. A damaged ninth report can leave 8 as the newest valid result.',[(i,i%8) for i in range(1,11)])
 add('Test   Why does equality matter?','mg','time within cycle (ms)',[0,60,180,300,360,480,600],[0,40,90,150],[('motion',[(j*20,{2:150,8:130,17:40}.get(j,0)) for j in range(31)]),('limit',[(0,40),(600,40)])],'At 40 mg, decisions at 60 and 360 ms are exactly 300 ms apart. Both count. At 41 mg the second is weak. The two larger peaks cannot both count in this cycle.',[(60,0),(360,0)])
 return figs
def plot(f,can=None,top=0):
 title,unit,xlabel,xt,yt,cs,caption,marks=f
 svg=['<svg viewBox="0 0 540 200" width="100%" role="img" aria-label="'+escape(title+' '+caption,quote=True)+'">']
 def txt(x,y,t,s=11,col=ink,center=False):
  svg.append(f'<text x="{x}" y="{y}" font-size="{s}" fill="{col}" text-anchor="{"middle" if center else "start"}">{escape(str(t))}</text>')
  if can:
   can.setFillColor(col);can.setFont('Helvetica-Bold',s)
   (can.drawCentredString if center else can.drawString)(36+x,top-y,str(t))
 def line(pts,col,width,dash=False):
  svg.append('<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" fill="none" stroke="'+col+'" stroke-width="'+str(width)+'" '+('stroke-dasharray="6 3"' if dash else '')+'/>')
  if can:
   can.setStrokeColor(col);can.setLineWidth(width);can.setDash([6,3] if dash else [])
   p=can.beginPath();p.moveTo(36+pts[0][0],top-pts[0][1])
   for x,y in pts[1:]:p.lineTo(36+x,top-y)
   can.drawPath(p);can.setDash([])
 X=lambda x:53+467*(x-xt[0])/(xt[-1]-xt[0])
 Y=lambda y:150-114*(y-yt[0])/(yt[-1]-yt[0])
 txt(1,15,unit)
 for v in yt:line([(53,Y(v)),(520,Y(v))],'#c7d7dc',.7);txt(23,Y(v)+4,v,11,ink,True)
 for v in xt:txt(X(v),169,v,11,ink,True)
 txt(282,192,xlabel,12,ink,True)
 for i,(name,pts) in enumerate(cs):
  col=[blue,orange,teal][i];x=80+150*i
  line([(x,11),(x+25,11)],col,2.5,i>0);txt(x+30,15,name,12,col)
  line([(X(a),Y(b)) for a,b in pts],col,2.4,i>0)
 for a,b in marks:
  x=X(a);y=Y(b);radius=3 if len(marks)>5 else 5
  svg.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{teal}" stroke="white"/>')
  if can:
   can.setStrokeColor('#ffffff');can.setLineWidth(1);can.setFillColor(teal);can.circle(36+x,top-y,radius,stroke=1,fill=1)
 return ''.join(svg)+'</svg>'
