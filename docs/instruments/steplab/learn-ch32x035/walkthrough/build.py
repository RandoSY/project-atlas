"""Run with Python 3.10+ and reportlab. Build from the checked-in course sources."""
from pathlib import Path
from figures import figures,plot
charts=figures()
from html import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from zipfile import ZipFile,ZIP_DEFLATED
w=Path(__file__).resolve().parent
c=w.parent
l=c.parents[3]/'web/atlas/instruments/pedometer/learn'
url='https://randosy.github.io/project-atlas/atlas/instruments/pedometer/learn/'
pdf='StepLab-Source-Walkthroughs.pdf'
bundle='StepLab-Study-Pack.zip'
out=l/'walkthrough.html'
source='https://github.com/RandoSY/project-atlas/tree/69177621e803580c7c637015d147cafb23e31768/docs/instruments/steplab/learn-ch32x035/'
paths={p.name[:2]:p/str(p.name[3:])/(p.name[3:]+'.ino') for p in sorted(c.glob('[01][0-9]_*')) if p.is_dir()}
paths.update({s:paths['10'].with_name(s+'.h') for s in ['Carrier','Walk','Journal']})
paths['Test']=w/'check.cpp'
assert len(paths)==14
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Read the StepLab source · Project ATLAS</title><style>
*{box-sizing:border-box}body{margin:0;background:#edf3f4;color:#102f45;font:17px/1.52 system-ui}main{max-width:940px;margin:auto;padding:16px}a,summary{color:#006075;font-weight:700;cursor:pointer}h1,h2,h3{line-height:1.14;margin:.45em 0}h1{font-size:clamp(30px,5vw,48px)}.intro,article,aside{background:white;border-radius:14px;padding:clamp(14px,3vw,28px);margin:16px 0}.intro{background:#10354c;color:white}.intro a{color:#ffda76}.contents{display:flex;flex-wrap:wrap;gap:8px}.contents a{background:white;padding:6px 10px;border-radius:6px;border:1px solid #adcccc}.contents a:hover{background:#ffdf91}small{font-weight:700;letter-spacing:1px}aside{border-left:6px solid #007467}details{background:#e6f5ef;padding:12px;margin:16px 0}section{border-top:1px solid #bdcecf;margin:20px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#102f45;color:#f7fbff;padding:12px;border-radius:10px;font:14px/1.55 monospace}pre span{display:grid;grid-template-columns:3.5ch minmax(0,1fr);gap:1ch}pre i{font-style:normal;color:#83dfcb;text-align:right;user-select:none}article:target{box-shadow:0 -5px #008675}p{margin:.7em 0}main a{overflow-wrap:anywhere}figure{background:#f5faf9;margin:18px 0;padding:14px;border-radius:10px}figure svg{font-family:system-ui;font-weight:600}figcaption{font-size:16px}@media(max-width:550px){figure{margin:12px -11px;padding:7px}figure svg text{font-size:14px}}
</style></head><body><main id="lessons"><div class="intro"><small>PROJECT ATLAS / INSTRUMENT 06 / XIAO CH32X035</small><h1>Read the StepLab source</h1><p>Choose a sketch. Predict what it will do, inspect the numbered lines and run one controlled change. Open the green panel to compare your reasoning.</p>
<a href="./">Course</a> · <a href="Replay.html">Replay</a> · <a href="StepLab-CH32X035-Programmers-Guide.pdf">Original guide</a> · <a href="StepLab-Source-Walkthroughs.pdf">Reading notes PDF</a> · <a href="StepLab-Study-Pack.zip">Offline study pack</a></div>
<div class="contents">'''
for k,f in paths.items():html+=f'<a href="#p{k}">{k+" "+f.stem if k.isdigit() else f.name}</a>'
html+='''</div><aside><b>Choose the correct carrier before uploading.</b> Export walks first. On original Run 1 use RUN1 1 in 02, 04, 08 and 09 and the separate Run1/StepLab 0.2 folder for 10. B2-R1 uses RUN1 0 and StepLab 0.3. The final walkthrough follows 0.3 on CH32X035. Keep all headers with the sketch. <a href="../versions/">Identify the board</a>.</aside>'''
can=Canvas(str(l/pdf),pagesize=(612,792),invariant=1)
can.setTitle("StepLab | Source walkthroughs and bench notes")
ink='#113348';green='#006c64'
def label(x,y,t,size=11,color=ink,font='Helvetica-Bold'):
 can.setFillColor(color);can.setFont(font,size);can.drawString(x,y,t)
def para(x,y,t,width,size,leading):
 for line in simpleSplit(t,'Helvetica',size,width):
  label(x,y,line,size,ink,'Helvetica');y-=leading
 return y
for page,chunk in enumerate((w/'lessons.txt').read_text().strip().lstrip('#').split('\n#'),1):
 head,*notes=chunk.splitlines()
 k,title,q,answer=head.split('|')
 f=paths[k]; lines=f.read_text().splitlines()
 num=k if k.isdigit() else '10'
 ident='PROGRAM '+num+'   /   '+f.name
 can.bookmarkPage(k);can.addOutlineEntry(ident,k)
 can.setFillColor(ink);can.rect(0,696,612,96,fill=1,stroke=0)
 label(38,757,'PROJECT ATLAS    /    STEPLAB     +     '+ident,10,'#91e4d0')
 label(38,718,title,20,'#ffffff')
 label(38,672,'PREDICT',10,green)
 y=para(38,653,q,533,12,15)-10
 html+=f'<article id="p{k}"><small>{ident}</small><h2>{title}</h2><p>{q}</p><details><summary>Check your prediction</summary><p>{answer}</p></details>'
 fig=charts[page-1]
 html+=f'<figure><small>SIMULATION / {fig[0]}</small>{plot(fig)}<figcaption>{fig[6]}</figcaption></figure>'
 if k=='10':html+='<p><a href="https://github.com/RandoSY/project-atlas/blob/199fcf703917591e51925e86b3aeea50de7aae55/docs/instruments/steplab/learn-ch32x035/walkthrough/desktop/lab10-observations.md">Lab 10 field notebook and worked results</a></p>'
 if k=='10':html+='<p>Follow the headers next. <a href="#pCarrier">Carrier</a> · <a href="#pWalk">Walk</a> · <a href="#pJournal">Journal</a> · <a href="#pTest">Desktop test</a></p>'
 if k in ['07','Walk']:html+='<a href="Replay.html">Run the two replay experiments</a>'
 entries=[(int(s.split(' ')[0]),*s.split(' ',1)[1].split(' / ',1)) for s in notes]
 assert entries[0][0]==1
 dense=len(entries)>=8
 for (start,name,body),stop in zip(entries,[e[0]-1 for e in entries[1:]]+[len(lines)]):
  assert start<=stop
  fragment=''.join(f'<span><i>{i}</i><bdi>{escape(lines[i-1])}</bdi></span>' for i in range(start,stop+1))
  html+=f'<section><h3>{name}</h3><p>{body}</p><pre>{fragment}</pre></section>'
  if dense and k!="Walk":
   label(38,y,f'{start}-{stop}',9,green)
   y=para(88,y,body,480,9.1,10.1)-3
  else:
   label(38,y,f'{start}-{stop}',10,green);label(93,y,name,12);y-=16
   y=para(93,y,body,477,10.5,12.6)-7
 print(k,round(y))
 assert y>163
 checkY=min(y-12,210)
 if y>286:
  label(39,y-4,'BENCH NOTES    /    prediction, observation and one change to try',10,green)
  can.setStrokeColor('#bdd4d7')
  for pos in range(int(y)-31,230,-24):can.line(38,pos,572,pos)
 can.setFillColor('#e5f4ee');can.roundRect(34,checkY-97,544,111,10,fill=1,stroke=0)
 label(48,checkY-4,'CHECK YOUR PREDICTION',10,green)
 assert para(48,checkY-23,answer,513,11,14)>checkY-108
 label(38,41,'Open numbered source  /  '+f.name,10,green)
 can.linkURL(url+'walkthrough.html#p'+k,(38,32,260,55))
 label(320,41,'Course and board selection',10,green);can.linkURL(url,(310,32,490,55))
 label(527,41,f'{page:02} / 21',10)
 can.showPage()
 nextkey=list(paths)[page%len(paths)]
 html+=f'<a href="#lessons">Contents</a> · <a href="#p{nextkey}">Next · {paths[nextkey].stem}</a></article>'
for i in range(7):
 can.bookmarkPage('chart'+str(i));can.addOutlineEntry('Figures '+str(2*i+1)+' and '+str(2*i+2),'chart'+str(i))
 can.setFillColor(ink);can.rect(0,729,612,63,fill=1,stroke=0)
 label(36,752,'STEPLAB   /   WAVEFORMS AND TIMING     +     SIMULATED EXAMPLES',12,'#ffffff')
 for j in range(2):
  y=697-338*j
  fig=charts[2*i+j];label(36,y,fig[0],16)
  plot(fig,can,y-14)
  assert para(36,y-228,fig[6],540,11.5,15)>y-299
  label(36,y-302,'Read the numbered code',10,green)
  can.linkURL(url+'walkthrough.html#p'+list(paths)[2*i+j],(36,y-310,246,y-288))
 label(527,35,f'{15+i} / 21',10)
 can.showPage()
can.save()
html+='''<aside><h2>Can you retrieve a real walk?</h2><p>Desktop checks passed with simulated data and memory. Hardware verification remains open. Use a bench trial with no valuable history. Send START, generate observed movements, send MARK, then STOP. Compare the two LAP rows with REPORT. Record the ID and wait for SAVED. After a normal power cycle request REPORT and HISTORY and compare the ID, count and final threshold. A RAM ONLY result needs immediate serial capture before reset.</p><p>Repeat a fixed-threshold trial with 20 independently observed footfalls. Log walker code, placement, gait, missed steps and extra beeps. Choose a setting and validate on a fresh walk. Keep the live stream separately to study individual mistakes.</p></aside></main></body></html>'''
out.write_text(html)
with ZipFile(l/bundle,'w',ZIP_DEFLATED) as z:
 with ZipFile(c/'StepLab-CH32X035-Ten-Programs.zip') as old:
  for n in old.namelist():z.writestr(n,old.read(n))
 for f in ['lessons.txt','check.cpp','build.py','figures.py','README.md']:z.write(w/f,'StepLab-Course/walkthrough/'+f)
 for src in (w/'desktop').iterdir():
  if src.is_file() and src.suffix in ('.sh','.md','.h','.cpp'):z.write(src,'StepLab-Course/walkthrough/desktop/'+src.name)
 z.write(l/pdf,'StepLab-Course/'+pdf)
 z.writestr('StepLab-Course/walkthrough.html',html.replace('href="./"', 'href="README.md"').replace('../versions/',url+'../versions/').replace(' · <a href="StepLab-Study-Pack.zip">Offline study pack</a>',''))
