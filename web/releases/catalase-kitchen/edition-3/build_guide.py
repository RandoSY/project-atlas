from pathlib import Path
from math import exp
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, Flowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parents[2]/'atlas/catalase-fem/downloads/kitchen-edition-3/Catalase_in_the_Kitchen_Edition_3.pdf'
ART=ROOT/'assets'
FOAM=ART/'foam-comparison.png'
ENZYME=ART/'protein-folding.png'
for n,f in [('Body','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Italic','DejaVuSans-Oblique.ttf')]:
    pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Italic',boldItalic='Bold')
NAVY=colors.HexColor('#17394a'); TEAL=colors.HexColor('#087e86'); INK=colors.HexColor('#22333d')
PALE=colors.HexColor('#eaf5f4'); ORANGE=colors.HexColor('#b65425'); LINE=colors.HexColor('#ccdadd')
W=528
S={
 'body':ParagraphStyle('body',fontName='Body',fontSize=9.6,leading=13.7,textColor=INK,spaceAfter=7),
 'small':ParagraphStyle('small',fontName='Body',fontSize=8.2,leading=11.4,textColor=INK,spaceAfter=5),
 'tiny':ParagraphStyle('tiny',fontName='Body',fontSize=7.6,leading=10.3,textColor=INK,spaceAfter=4),
 'h1':ParagraphStyle('h1',fontName='Bold',fontSize=22,leading=26,textColor=NAVY,spaceAfter=13),
 'h2':ParagraphStyle('h2',fontName='Bold',fontSize=12.4,leading=16,textColor=TEAL,spaceBefore=8,spaceAfter=6),
 'title':ParagraphStyle('title',fontName='Bold',fontSize=35,leading=39,textColor=NAVY,spaceAfter=14),
 'deck':ParagraphStyle('deck',fontName='Body',fontSize=14,leading=20,textColor=TEAL,spaceAfter=10),
 'cap':ParagraphStyle('cap',fontName='Body',fontSize=8.2,leading=11.3,textColor=colors.HexColor('#526974'),spaceAfter=10),
 'center':ParagraphStyle('center',fontName='Bold',fontSize=17,leading=23,textColor=TEAL,alignment=TA_CENTER,spaceAfter=10),
}
story=[]
def P(t,style='body'): return Paragraph(t,S[style])
def p(t,style='body'): story.append(P(t,style))
def h(t): p(t,'h2')
def page(n,t):
    if story: story.append(PageBreak())
    p(f'{n:02d}  /  CATALASE IN THE KITCHEN','cap');p(t,'h1')
def box(t,warning=False):
    tb=Table([[P(t,'body')]],colWidths=[W]);tb.setStyle(TableStyle([
      ('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#fff1e7') if warning else PALE),
      ('BOX',(0,0),(-1,-1),.6,LINE),('LEFTPADDING',(0,0),(-1,-1),11),('RIGHTPADDING',(0,0),(-1,-1),11),
      ('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),4)]));story.extend([tb,Spacer(1,8)])
def table(headers,rows,widths=None,style='small',blankheight=None):
    data=[[P(escape(str(x)),'small') for x in headers]]+[[P(str(x),style) for x in r] for r in rows]
    t=Table(data,colWidths=widths or [W/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT',rowHeights=([None]+[blankheight]*len(rows)) if blankheight else None)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PALE),('TEXTCOLOR',(0,0),(-1,0),NAVY),
      ('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.8,TEAL),('GRID',(0,1),(-1,-1),.4,LINE),
      ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.extend([t,Spacer(1,8)])
def art(path,width=W):
    from PIL import Image as PI
    with PI.open(path) as im: a,b=im.size
    story.append(Image(str(path),width=width,height=width*b/a))
def steps(items):
    for i,t in enumerate(items,1):p(f'<b>{i}.</b> {t}')
def lines(label,n=2):
    p(label,'small');t=Table([[''] for _ in range(n)],colWidths=[W],rowHeights=22)
    t.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,-1),.35,LINE)]));story.extend([t,Spacer(1,8)])

class DiskDiagram(Flowable):
    def __init__(self):Flowable.__init__(self);self.width=W;self.height=116
    def draw(self):
        c=self.canv
        for i,(title,label) in enumerate([('1  LOAD','3 s dip; one consistent blot'),('2  RELEASE','Start at first liquid contact'),('3  RECORD','Stop on return to surface')]):
            x=12+i*178;c.setFont('Bold',10);c.setFillColor(TEAL);c.drawString(x,103,title)
            c.setStrokeColor(LINE);c.setFillColor(PALE);c.rect(x+28,29,70,59,fill=1,stroke=1)
            c.setStrokeColor(TEAL);c.line(x+28,74,x+98,74)
            yy=[63,34,74][i];c.setFillColor(ORANGE);c.ellipse(x+54,yy-2,x+72,yy+2,fill=1,stroke=0)
            if i==2:
                c.setStrokeColor(TEAL);c.line(x+109,38,x+109,74);c.line(x+109,74,x+105,68);c.line(x+109,74,x+113,68)
            c.setFont('Body',7.8);c.setFillColor(INK);c.drawString(x,12,label)

class PressureDiagram(Flowable):
    def __init__(self):Flowable.__init__(self);self.width=W;self.height=150
    def draw(self):
        c=self.canv;c.setStrokeColor(TEAL);c.setLineWidth(1.5)
        c.roundRect(23,26,146,97,9,fill=0,stroke=1)
        c.setFillColor(PALE);c.rect(25,28,142,24,fill=1,stroke=0)
        c.setFont('Body',8.3);c.setFillColor(INK)
        c.drawCentredString(96,100,'measured gas space');c.drawCentredString(96,85,'Vg after injection');c.drawCentredString(96,36,'6 mL liquid; no soap')
        c.line(169,112,213,112);c.line(213,112,213,79);c.line(213,79,251,79)
        c.roundRect(251,58,70,41,5,fill=0,stroke=1);c.drawCentredString(286,80,'dry splash');c.drawCentredString(286,67,'trap')
        c.line(321,79,360,79);c.roundRect(360,58,134,41,5,fill=0,stroke=1)
        c.drawCentredString(427,81,'pressure sensor');c.drawCentredString(427,67,'to data logger')
        c.line(200,112,200,132);c.line(192,132,208,132);c.drawString(218,128,'controlled vent / relief')
        c.line(76,123,76,142);c.drawString(86,136,'injection port')
        c.setFont('Body',7.4);c.drawString(22,9,'Schematic connection layout. Use a rated vessel and documented compatible fittings.')

class Curve(Flowable):
    def __init__(self):Flowable.__init__(self);self.width=W;self.height=158
    def draw(self):
        c=self.canv;x0,y0=50,31;ww,hh=447,101
        c.setStrokeColor(LINE);c.setFillColor(INK);c.setFont('Body',7.8)
        for j in range(5):
            y=y0+j*hh/4;c.line(x0,y,x0+ww,y);c.drawRightString(x0-7,y-3,str(j))
        for t in (0,30,60,90,120,150,180):c.drawCentredString(x0+ww*t/180,y0-12,str(t))
        c.setStrokeColor(TEAL);c.setLineWidth(2);pth=c.beginPath();pth.moveTo(x0,y0);pth.lineTo(x0,y0+.415*hh/4)
        for t in range(1,181):pth.lineTo(x0+ww*t/180,y0+(.415+2.96*(1-exp(-t/90)))*hh/4)
        c.drawPath(pth)
        c.setStrokeColor(ORANGE);c.setLineWidth(2.5)
        c.line(x0+ww*5/180,y0+(.415+2.96*(1-exp(-5/90)))*hh/4,x0+ww*25/180,y0+(.415+2.96*(1-exp(-25/90)))*hh/4)
        c.setFont('Body',7.7);c.setFillColor(ORANGE);c.drawString(x0+65,y0+20,'Example early segment; choose from your own trace')
        c.setFillColor(NAVY);c.setFont('Bold',8.5);c.drawString(50,144,'Pressure rise (kPa)');c.drawRightString(497,144,'SCHEMATIC - NOT MEASURED DATA')
        c.setFont('Body',8);c.drawCentredString(270,4,'Time after injection (s)')

page(1,'')
p('Catalase in<br/>the Kitchen','title')
p('How much oxygen? How fast?<br/>Three ways to investigate one enzyme.','deck')
p('<b>Randall S. Young</b> | Home and classroom laboratory<br/>Edition 3 - reviewed and illustrated | December 13, 2026','small')
art(FOAM)
p('Conceptual scene: raw potato, heated potato, and yeast suspension. This is one possible pattern, not a set of measured results.','cap')
table(['Route','Measurement','Suggested session*'],[
 ['A. See and compare','Soap-foam height; an indirect activity index','20-30 min'],
 ['B. Time and repeat','Filter-disk rise time; an indirect activity index','35-50 min'],
 ['C. Instrument and model','Gas-pressure slope; an estimate of gas evolution','45-75 min; supervised lab']], [116,285,127])
p('*Times exclude stock preparation and equipment setup. Start with A; use B for accessible comparisons. C requires a checked pressure apparatus.','cap')
box('<b>The investigation:</b> Why does adding peroxide produce bubbles, how does heating change the response, and how confidently can we measure that change? Your observations come first; the equations help explain them.')
p('<b>Guide map:</b> Science p. 2 | Preparation p. 3 | Methods pp. 4-9 | Interpretation p. 10 | Recording sheets pp. 11-13 | Critical review pp. 14-15 | References p. 16.','small')

page(2,'What the bubbles can tell us')
p('Catalase is a protein enzyme found in many organisms, including potato and baker\'s yeast. It accelerates hydrogen peroxide decomposition. The released oxygen can form bubbles; soap makes those bubbles easier to collect as foam. [1]')
p('2 H<sub>2</sub>O<sub>2</sub> → 2 H<sub>2</sub>O + O<sub>2</sub>','center')
p('Hydrogen peroxide → water + oxygen gas. Catalase is the catalyst, not a reactant consumed in this equation.','cap')
art(ENZYME)
table(['Folded protein','After sufficiently strong heat treatment'],[
 ['The folded structure supports catalysis. Typical heme catalases use iron held in a heme group; many form four-subunit assemblies.','Loss of the functional fold can greatly reduce activity. Denaturation does not ordinarily mean chopping the amino-acid chain into pieces.']], [264,264])
p('Figure 1. Conceptual protein-folding artwork adapted from the supplied illustration. It is not an experimentally determined catalase structure, a scale model, or a depiction of its four subunits. The extended ribbon is a teaching simplification; actual denatured proteins can remain partly folded or aggregate. [1,2]','cap')
box('<b>No universal temperature switch:</b> There is no general rule that catalase works only below 40 °C or instantly stops above 60 °C. Source, exposure time, solution conditions, and whether the enzyme is inside cells all matter. Compare heated and unheated samples at the <b>same assay temperature</b>. [3]')
p('<b>Two important limits.</b> Fizz demonstrates peroxide-decomposing activity; it does not prove that yeast cells are alive. A diminished signal after heating supports heat-sensitive catalysis, but this simple assay does not uniquely identify the catalyst or measure protein structure.')

page(3,'Prepare a fair, manageable experiment')
box('<b>Before starting:</b> Wear splash goggles; use 3% household peroxide or dilutions only. Work on a tray, keep mixtures away from food, and do not taste anything. Adults handle knives, blenders, and boiling water. Keep A and B open. Use C only with the checked apparatus on pp. 7-8. <b>Do not combine peroxide with vinegar</b>; an open cup does not remove the chemical concern. [6]',True)
h('Yeast stock: nominal 1% mass/volume')
p('Rehydrate 1.0 g plain active dry yeast in about 80 mL water near 35 °C for 10 minutes. Cool to room temperature and add water to a <b>final volume of 100 mL</b>. Add no sugar. Mix before every withdrawal, label the batch, and use it during the session. Check a standard sample at the beginning and end to detect drift.')
h('Potato pieces for Method A')
p('Use one potato. Dice into similar pieces about 5 mm across. Weigh 2.0 g per raw treatment and an equal <b>pre-heating mass</b> for each heated treatment. Boil the control pieces for 5 minutes after the water returns to boiling; drain and cool. This is a starting preparation, not a guarantee of zero activity. Verify the control; record any additional heating.')
h('Potato extract for Methods B and C')
p('Blend 50 g diced potato with <b>100 mL measured cold water</b> for about 20 seconds. Chill the cup in an external ice bath; do not add an unmeasured handful of ice to the extract. Strain through cheesecloth, let starch settle for 10-15 minutes, and decant the upper liquid. Coffee-filter that liquid only if needed. Record recovered volume and any dilution. Keep the stock chilled, but equilibrate each aliquot to its assay temperature.')
h('Heat-treated stock control')
p('Place 10 mL of the same yeast stock or extract in a suitable heat-resistant, loosely covered tube in a near-boiling water bath for 5 minutes after warming through. Do not tightly seal it. Cool, restore any evaporated water to the original marked volume, and mix. Test it alongside an unheated aliquot; record the treatment and residual signal.')
h('Dilutions, cleanup, and pilot checks')
p('For nominal 1% peroxide, mix 1 measured volume of 3% stock with 2 volumes of water. Use clean tools and label every dilution. Rinse splashes promptly with water. Follow product labels and local classroom rules for disposal; remove solids, and dispose of small dilute residues as permitted. Do not mix wastes with other cleaners.')
p('<b>Pilot first:</b> Confirm a measurable unheated response and low blanks before collecting a comparison. The exact revised quantities and timing in this guide have been reviewed, but have not been bench-validated as a complete protocol.','small')

page(4,'Method A | See and measure the foam')
art(FOAM)
p('Figure 2. Left to right: raw potato, heated potato, yeast suspension. The drawing illustrates a possible response. Foam heights, liquid depths, and ordering are not predictions or measurement scales. Read quantities below, not from the artwork.','cap')
table(['Use identical open cups, at least 250 mL','Additions per treatment'],[
 ['1. Raw potato','2.0 g raw potato + 5.0 mL water'],
 ['2. Heated potato','Pieces from 2.0 g raw potato, heated and cooled + 5.0 mL water'],
 ['3. Yeast','5.0 mL freshly mixed yeast stock'],
 ['4. Reagent blank (recommended)','5.0 mL water; no tissue or yeast']], [249,279])
p('Each cup also receives <b>10.0 mL of 3% peroxide + 2 drops of the same plain dish soap</b>. Nominal peroxide concentration after liquid additions is about 2%. Tissue volume and water content are not normalized. Use a metric ruler and timer.','small')
steps([
 'Prepare peroxide and soap in a cup; swirl gently without making suds. Record any existing foam. Run <b>one cup at a time</b> with a separate timer, or assign a timer to each cup.',
 'Add the measured treatment and start timing immediately. Use the same gentle mixing action for every trial. Measure the <b>foam layer only</b>, from the liquid/foam boundary to the top, at 30, 60, and 120 seconds.',
 'Record foam height in millimetres, initial foam, temperature, and any overflow. Repeat each treatment three times with clean cups and fresh reagents if making a quantitative comparison.'
])
box('<b>Interpretation:</b> (Height at 30 s - initial height) / 30 s is an <b>apparent foam-growth index</b>, not an oxygen-production rate. Soap, geometry, foam collapse, and the sample matrix affect it. Equal tissue mass is not equal catalase dose. Yeast need not foam most.')

page(5,'Method B | Time a floating disk')
p('A paper disk takes up enzyme-containing liquid. Oxygen retained on and in the disk can make it rise. The elapsed time reflects both gas generation and physical effects such as wetting, bubble adhesion, and buoyancy. [4]')
story.append(DiskDiagram())
p('Figure 3. Timing starts at first contact with peroxide and ends when the disk returns to the surface after sinking. Use this definition for every trial.','cap')
table(['Materials','Keep constant'],[
 ['One hole punch and one type of filter paper','Disk diameter, paper batch, dip and blot procedure'],
 ['Potato extract or yeast stock','Batch, dilution, temperature, and gentle remixing'],
 ['Identical narrow open vessels','Peroxide depth 40-50 mm; choose and record one depth'],
 ['Peroxide solution, tweezers, timer','Start with nominal 3%; pilot a dilution if needed']], [218,310])
steps([
 'Dip one disk fully in the enzyme sample for exactly 3 seconds. Touch it once to a fresh part of a paper towel for a consistent 1-second blot. Do not squeeze it.',
 'Release flat at the peroxide surface and start timing at <b>first contact</b>. The disk should sink before rising. Stop when it returns to the surface.',
 'If it never sinks, sticks to the wall, folds, or traps air immediately, record an invalid trial and repeat. Do not call this a zero-second reaction. Pilot a diluted enzyme stock if rises are too fast to time.',
 'Use a new disk and <b>fresh peroxide aliquot for every trial</b>. Run five valid disks per condition. Change condition order between blocks to reduce time-of-session bias.',
 'Stop at 180 seconds if no rise occurs. Record <b>&gt;180 s, no rise observed</b>, not zero activity. Run water-loaded disks and heat-treated enzyme disks as controls.'
])
box('<b>Report:</b> List all five times and the median. For uncensored observations, 1 / median time (s<super>-1</super>) is an <b>inverse-time activity index</b>. Do not label it enzyme units. If the median is &gt;180 s, report the index as &lt;0.0056 s<super>-1</super>; do not invent an exact value.')

page(6,'Change one thing; keep the controls')
table(['Question','Suggested comparison','What must stay fixed'],[
 ['Does dose matter?','0.25, 0.50, and 1.00 strengths of one stock','Same final liquid volume and peroxide concentration; add water to compensate.'],
 ['Does substrate matter?','B: 3%, 1.5%, 0.75%, 0.375%, and 0% peroxide','Same disk procedure, depth, enzyme stock, and temperature. C uses its own smaller-dose series on p. 8.'],
 ['Does assay temperature matter?','About 5, 22, and 37 °C','Equilibrate both components; record actual temperature and exposure time.'],
 ['Does prior heating matter?','Unheated and heat-treated aliquots of one stock','Cool both to the same assay temperature; restore evaporation losses.'],
 ['Does source matter?','Potato versus yeast, as an exploratory comparison','Report source mass and preparation. Do not infer enzyme-level efficiency.']], [120,179,229])
h('A useful minimum control set')
table(['Control','Reason'],[
 ['Peroxide + water; no added enzyme source','Measures reagent background, handling artifacts, and contamination. For B, use a water-loaded disk.'],
 ['Enzyme source + water; no peroxide','Checks mixing, trapped air, or endogenous gas production. No added sugar does not guarantee zero CO₂.'],
 ['Heat-treated stock + peroxide','Tests the effect of heating. Low activity supports a heat-sensitive component; it is not proof of catalase identity.'],
 ['A standard unheated sample at start and end','Detects changes in stock activity, peroxide, or apparatus during the session.']], [206,322])
h('pH is an optional classroom extension')
p('Use teacher-prepared, peroxide-compatible buffers of known pH, not vinegar or baking-soda mixtures. Keep buffer identity and concentration consistent where feasible, include a blank for each buffer, and measure the <b>final reaction pH</b>. Household additives can change gas production or foam independently of enzyme activity. Omit pH if these controls are unavailable.')
p('<b>Replication:</b> Five disks from one extract are technical repeats. To generalize to potatoes, yeast batches, or species, prepare independent biological batches and repeat the comparison.','small')

page(7,'Method C | Measure gas pressure')
p('In a fixed gas volume at stable temperature, accumulated oxygen raises pressure. A pressure sensor measures <b>total gas pressure</b>, not oxygen specifically. Blanks and controlled conditions make oxygen evolution a reasonable interpretation. [5]')
story.append(PressureDiagram())
box('<b>Equipment gate:</b> Use a laboratory gas-pressure system or a pressure-rated plastic vessel with compatible rated closures, tubing, a controlled vent, and an appropriate relief provision. A random plastic bottle is not automatically a validated pressure vessel. Do not use glass for this version of the experiment. If the assembly limits are unknown, use A or B.',True)
h('What must be known before closing the system')
steps([
 'Document the sensor range, whether it reads <b>absolute or gauge</b> pressure, and the permitted working pressure of every component. The lowest limit governs.',
 'Measure the effective gas volume: vessel volume minus liquids and immersed objects, plus connected gas-filled tubing and chambers. Avoid a flexible vessel that changes volume appreciably.',
 'Protect the sensor from liquid, splashes, aerosols, and condensation according to its manufacturer. A dry trap helps prevent carryover; it is not a guarantee of vapor compatibility. Keep tubing above the liquid.',
 'Equilibrate the bath and vessel while vented, then close and verify a stable baseline. Check leakage using the manufacturer\'s procedure at the planned working pressure. Keep temperatures stable and log temperature as well as pressure.'
])
h('BMP280: useful engineering exercise, conditional suitability')
p('Bosch specifies <b>300-1100 hPa absolute</b> (30-110 kPa) for the BMP280. Available headroom is 110 kPa minus the <b>measured local absolute pressure</b>, not a fixed 10 kPa. The small chip has no tubing port; an enclosure must be gas-tight while protecting electronics. Its atmospheric-sensing specification does not certify it for wet peroxide gases. Prefer a purpose-built laboratory sensor for classroom use. [7]')
p('Sensor range, pressure-vessel strength, and chemical compatibility are three separate requirements. A wider-range sensor does not make an unsuitable bottle safe.','cap')

page(8,'Size for all the gas, not just the first seconds')
p('These are <b>calculated estimates, not measured results</b>. They assume nominal concentrations, dilute-solution density near 1 g/mL, ideal gas behavior, a rigid vessel, and complete peroxide decomposition. Check the actual product concentration and apparatus.')
box('<b>Revised starting charge:</b> 2.00 mL of nominal 1% peroxide + 3.00 mL water, then 1.00 mL enzyme working stock. Total liquid = 6.00 mL; initial peroxide after mixing ≈ <b>0.333%</b>. In a measured 250 mL internal vessel with negligible extra gas volume, final headspace ≈ 244 mL.')
h('Worked room-temperature example')
p('Peroxide mass ≈ 2.00 mL × 0.010 g/mL = 0.020 g.<br/>Oxygen amount = 0.020 g / (2 × 34.014 g/mol) = 0.000294 mol.<br/>ΔP<sub>gas</sub> = nRT / V<sub>gas</sub> = 0.000294 × 8.314 × 295.15 / 0.244 ≈ <b>2.96 kPa</b>.','body')
p('Use R = 8.314 kPa·L·mol<super>-1</super>·K<super>-1</super>, volume in litres, and T in kelvin. At 101.3 kPa ambient pressure, injecting 1 mL into a 245 mL initial headspace adds about <b>0.42 kPa</b> mechanically. Total predicted rise ≈ 3.38 kPa, before thermal and measurement allowances.')
table(['Peroxide aliquot*','Final peroxide','Calculated gas rise at 22 °C'],[
 ['2 mL at 0.25%','0.083%','0.74 kPa'],
 ['2 mL at 0.50%','0.167%','1.48 kPa'],
 ['2 mL at 1.00%','0.333%','2.96 kPa']], [188,126,214])
p('*Each trial also contains 3 mL water and 1 mL enzyme stock. Gas rises exclude the injection step. At 37 °C the 1% aliquot yields about 3.11 kPa; recalculate at the highest planned temperature. More enzyme changes speed, not the peroxide-limited maximum gas yield.','cap')
box('<b>Before each run:</b> Predicted full gas rise + injection step + a stated uncertainty margin must fit below both the sensor headroom and the assembly\'s documented working limit. For this guide, adopt a conservative trial ceiling of <b>no more than 5 kPa above ambient</b>, or the lower equipment limit, and reserve at least 1 kPa for uncertainty. Reduce the charge if it does not fit. This ceiling is not a vessel certification.',True)
p('<b>Why Edition 2 needed correction:</b> 2.5 mL of 3% peroxide can produce about 11.0 kPa gas rise in a 250 mL vessel, plus the injection step. At 101.3 kPa ambient, that would exceed the BMP280\'s 110 kPa upper measuring limit. Planning to vent after 15-30 seconds is not an acceptable substitute for sizing the full reaction.','small')

page(9,'Run C and fit a defensible early slope')
steps([
 'Choose one condition and record stock concentration, enzyme dilution, gas volume, and working limits. Use the starting charge on p. 8; add <b>no dish soap</b>. Pilot with diluted enzyme if needed.',
 'Bring the vessel, reagents, and bath to the selected temperature while vented. Close the checked system and log a stable 30-second baseline, preferably at least once per second.',
 'Introduce 1.00 mL enzyme working stock through a suitable injection port and mark t = 0. Use a manufacturer-compatible needle-free fitting where possible; only a trained instructor handles a sharp needle. Apply the same gentle swirl in every trial.',
 'Log for up to 3 minutes while monitoring the pre-set limit. Vent promptly if approaching it. At the end, vent fully before opening. Rinse and use fresh reagents for each of at least three trials per condition.',
 'Run a water-injection blank and the other relevant controls. Choose the earliest approximately linear interval after injection/mixing transients. Often 15-30 seconds is usable, but do not force a straight-line fit to a curved or clipped trace. Report the actual interval.'
])
story.append(Curve())
p('Figure 4. Synthetic teaching curve showing an injection step and subsequent gas accumulation. No experimental data are shown. Choose the fit interval from your actual trace, using the same stated rule across conditions.','cap')
box('<b>Pressure slope:</b> Fit P = a + bt to the selected interval. If time is in seconds, 60b gives kPa/min. Subtract a comparable blank slope where justified and keep the raw values. A constant baseline subtraction changes the intercept, not the slope. Report spread across runs and any exclusions.')
p('<b>No injection port?</b> A small open inner cup can hold the enzyme separately until the sealed vessel is tilted. Include the cup\'s displacement when measuring gas volume. Avoid spilling liquid into sensor lines. This removes the injection-volume step but still produces mixing transients.','small')

page(10,'Interpret, troubleshoot, and extend')
table(['Measure','What you may report','What it does not establish'],[
 ['Foam','Apparent foam growth in mm/s; raw heights and repeats','Moles of oxygen, purified-enzyme activity, or a species ranking'],
 ['Floating disk','Median time, individual times, and inverse-time index','A direct chemical rate or zero activity for a non-rising disk'],
 ['Pressure','Blank-corrected early gas-pressure slope, fit window, and repeats','Oxygen identity, intrinsic enzyme kinetics, or total dissolved + gaseous oxygen']], [86,215,227])
h('Optional physical conversion')
p('At constant gas volume and temperature, apparent headspace gas-evolution rate = <b>(V<sub>gas</sub>/RT) × dP/dt</b>. With L, kPa, K, and minutes, the result is mol/min. Multiply by 10<super>6</super> for µmol/min. Peroxide consumption is twice the oxygen-molar rate if the catalase reaction accounts for the signal. Dissolved oxygen, gas-transfer delay, leaks, temperature drift, and vessel expansion limit this estimate.')
p('When comparing temperatures, convert pressure slopes using each run\'s temperature; raw kPa/min values also depend on T. Do not infer K<sub>m</sub>, V<sub>max</sub>, or catalytic efficiency from these few crude-extract trials.','small')
table(['Observation','Check before interpreting'],[
 ['Little response','Peroxide age, extract activity, temperature, dilution, and method sensitivity. Fizz is not a yeast-viability test.'],
 ['Heated control still responds','Residual activity, unequal heating, contamination, and non-enzymatic background. Record it; do not erase it.'],
 ['Foam overflow / disk never sinks','Mark the trial invalid or above-range. Reduce the starting dose consistently; do not use the rim height or zero seconds as a result.'],
 ['Pressure rises in the blank','Thermal drift, injection compression, trapped gas, reagent background, or endogenous gas.'],
 ['Pressure plateaus early','Substrate depletion, enzyme inactivation, leaks, gas dissolution, sensor clipping, or changing vessel volume.']], [171,357])
h('From kitchen evidence to biological questions')
p('Compare trends across methods; their numerical units are not interchangeable. A useful next step is an independent extract batch or a controlled enzyme-dose series. Yeast in alginate beads is an optional extension, but bead size and diffusion introduce new variables.')
p('For ATLAS, this is the hands-on bridge to catalase sequence and structure studies. Shared activity motivates a comparative-genomics question; it does not by itself prove common ancestry, conserved sequence, an ancient enzyme\'s activity, or a CAT492 prediction. Test those claims with appropriate sequence, structural, and biochemical evidence.')

page(11,'Recording sheet A | Foam')
p('Name / group: __________________________  Date: ________________<br/>Question: ____________________________________________________')
p('Potato / yeast batch: __________________  Room temperature: ______ °C<br/>Cup shape / diameter: ______________  Soap brand / drops: __________<br/>Peroxide label concentration / opened date: ________________________','small')
p('Record mm of foam, not total liquid height. Use separate starts and fresh reagents. Three replicates are provided for each treatment.','cap')
rows=[]
for tr in ['Raw potato','Heated potato','Yeast','Reagent blank']:
    for rep in range(1,4):rows.append([tr,str(rep),'','','','',''])
table(['Treatment','Run','Initial mm','30 s mm','60 s mm','120 s mm','Notes'],rows,[114,35,65,65,65,67,117],blankheight=25)
lines('Heating time / temperature, sample masses, mixing procedure, and departures from protocol:',2)
lines('What did the controls show? What conclusion is justified?',2)
p('Apparent 30 s foam-growth index = (height at 30 s - initial height) / 30 s. Retain individual results; do not average overflow or invalid measurements into a numerical rate.','small')

page(12,'Recording sheet B | Floating disks')
p('Name / group: __________________________  Date: ________________<br/>Enzyme source / batch / dilution: _________________________________')
p('Disk diameter / paper: __________________  Peroxide depth: _____ mm<br/>Assay temperature: ______ °C  Dip: 3 s  Blot procedure: ______________<br/>Fresh peroxide aliquot for each trial: ______  Trial order: ______________','small')
table(['Condition','1 (s)','2 (s)','3 (s)','4 (s)','5 (s)','Median / note'],[
 ['Unheated standard','','','','','',''],['Heat-treated','','','','','',''],['Water-loaded disk','','','','','',''],['No peroxide','','','','','',''],['Test condition 1','','','','','',''],['Test condition 2','','','','','',''],['End standard','','','','','','']], [138,50,50,50,50,50,140],blankheight=37)
p('Define every condition, including nominal peroxide concentration and actual temperature. Write &gt;180 s for no rise by the cutoff. Log invalid disks and the reason separately.','cap')
lines('Condition definitions and exclusions:',3)
lines('Median, range, and inverse-time index (where calculable):',2)
box('<b>Check your inference:</b> Is the result larger than variation among repeats? Did standards drift? Are these five disks from one batch, or independent preparations? A no-rise observation is a detection limit, not proof of no chemistry.')

page(13,'Recording sheet C | Pressure')
p('Name / group: __________________________  Date: ________________<br/>Question / condition: __________________________________________')
table(['Before the run','Measured / documented value'],[
 ['Sensor model; absolute or gauge',''],['Sensor range; assembly working limit',''],['Ambient absolute pressure; chosen stop limit',''],['Gas volume after injection; temperature',''],['Peroxide aliquot concentration / volume; final concentration',''],['Enzyme working-stock dilution / volume',''],['Predicted full gas rise + injection step + margin','']], [303,225],blankheight=28)
p('Do not start until the full-gas calculation fits both apparatus and sensor limits. Retain raw time, pressure, and temperature files.','cap')
table(['Run / blank','T (°C)','Fit start-end (s)','Slope kPa/min','Blank-corrected','Notes / file'],[
 ['Blank','','','','',''],['1','','','','',''],['2','','','','',''],['3','','','','','']], [81,49,102,97,99,100],blankheight=35)
lines('Mean, standard deviation or range, and reason for fit-window choice:',2)
lines('Leak / temperature checks, exclusions, and interpretation:',2)
p('Suggested digital columns: run_id, condition, batch_id, time_s, pressure_kPa, temperature_C. State pressure type, gas volume, stock and final concentrations, and the heating history in metadata.','small')

page(14,'Critical review | What was retained and changed')
p('<b>Overall assessment:</b> The three-method progression is a strong instructional design: a visible phenomenon becomes a repeatable proxy measurement and then an instrumented physical model. Edition 2 also recognized several important practical problems. It needed stronger limits on inference, more reproducible preparation, and a corrected pressure protocol.')
table(['Edition 2 issue','Assessment and Edition 3 action'],[
 ['Fizz tests whether yeast is alive (pp. 1, 8)','<b>Not supported.</b> Catalase can function outside living cells. Changed to a check of measurable catalytic activity.'],
 ['Nearly all aerobes have catalase (p. 1)','<b>Too broad for this guide.</b> Changed to many organisms; other peroxide-defense systems exist.'],
 ['Boiled sample proves enzymatic identity (pp. 2, 8-9)','<b>Overclaim.</b> Heating changes tissue permeability and other chemistry. Use multiple blanks and say the response is consistent with heat-sensitive catalysis.'],
 ['Yeast most, potato some, boiled none (pp. 1, 4)','<b>Possible pattern, not a rule.</b> Retained as a conceptual example, with measured outcomes left open.'],
 ['Match enzyme mass to rank sources (pp. 4, 9)','<b>Not achieved by weighing tissue.</b> Wet potato mass, dry yeast mass, total protein, and active catalase amount are different quantities. No intrinsic efficiency ranking is claimed.'],
 ['Unmeasured ice; ambiguous 1% stock (p. 3)','<b>Reproducibility defect.</b> External ice bath; yeast brought to a stated final volume; heating losses restored.'],
 ['Start three foam cups together (p. 4)','<b>Unnecessary timing error.</b> Separate timed runs or separate observers; explicit baseline and repeated trials.'],
 ['Disk timing and peroxide reuse (p. 5)','<b>Ambiguous / contamination-prone.</b> A single timing definition, invalid-trial rules, fresh aliquots, and &gt;180 s censoring.'],
 ['pH with vinegar or baking soda (p. 6)','<b>Not approved as written.</b> Removed household acid treatment. Optional supervised, measured, compatible buffer experiment replaces it. [6]']], [188,340],style='small')
p('<b>Preserved:</b> the same core question, potato and yeast sources, heat comparison, foam/disk/pressure sequence, technical repeats, and the link to comparative biology. Exact practical choices in this revision are proposed classroom procedures, not newly collected findings.','small')

page(15,'Critical review | Pressure and illustrations')
table(['Issue','Correction or limitation'],[
 ['BMP280 headroom (pp. 6-7)','110 kPa is an <b>absolute</b> upper measurement limit. Subtract measured ambient pressure, then reserve margin. [7]'],
 ['2.5 mL of 3% peroxide; vent early (p. 7)','<b>Substantive calculation/design error.</b> Roughly 11 kPa gas rise can exceed the range. Reduced starting charge; size for complete reaction.'],
 ['Any plastic bottle; chip inside (pp. 2, 6)','<b>Insufficient equipment qualification.</b> Require documented pressure limits and gas compatibility. Separate wet reaction space from protected electronics.'],
 ['Always fit first 15-30 s (pp. 7-8)','<b>Conditional.</b> Choose an observed linear segment after transients; dilute overly fast reactions and disclose the interval.'],
 ['Plateau means exhausted peroxide (p. 8)','<b>Not unique.</b> Added inactivation, leaks, dissolution, vessel compliance, and clipping as alternatives.'],
 ['Pressure becomes oxygen moles (p. 9)','<b>Approximation.</b> Added measured gas volume, kelvin, units, blank effects, temperature corrections, and gas-transfer limitations.']], [191,337])
h('Illustration 1: kitchen scene and mechanism')
p('<b>Retain the kitchen comparison; revise the scientific labels.</b> The original is visually effective, but a foam column near overflow is a poor measurement model. Its “no reaction” and fixed yeast-versus-potato ordering are too absolute. The oxygen spheres are also ambiguous as molecules versus bubbles. Edition 3 uses an adapted three-cup scene, no overflow, and a caption identifying it as a possible outcome. The balanced equation is typeset separately.')
h('Illustration 2: active versus heated catalase')
p('<b>Retain the folding concept; reject the literal thresholds and broken chain.</b> “Active &lt;40 °C” and “heat-denatured &gt;60 °C” do not apply universally. Denaturation normally changes folding without severing the peptide backbone. “No substrate binding” and “no oxygen produced” are stronger than this lab can establish. The revised artwork removes these labels and shows an intact extended ribbon. It is explicitly a conceptual cartoon, not a verified catalase structure. [1-3]')
box('<b>Validation status:</b> Scientific claims and sensor specifications were checked against the cited sources; gas calculations were recomputed. The integrated Edition 3 protocol still requires a small pilot with the actual materials and apparatus before classroom adoption. No experimental results or successful hardware trials are claimed.')

page(16,'References, provenance, and next steps')
p('The numbered references support the concepts and corrections described in this guide. They do not certify this revised apparatus or its exact combined protocol. URLs are clickable; accessed December 13, 2026.','small')
refs=[
 ('1','RCSB PDB-101. Molecule of the Month: Catalase.','https://pdb101.rcsb.org/motm/57','Structure, heme active sites, and peroxide decomposition.'),
 ('2','OpenStax. Biology 2e, section 3.4: Proteins.','https://openstax.org/books/biology-2e/pages/3-4-proteins','Protein organization and denaturation without loss of the primary sequence.'),
 ('3','Fraser, M. J., and Kaplan, J. G. (1955). The alteration of intracellular enzymes, III. Journal of General Physiology 38:515-547.','https://doi.org/10.1085/jgp.38.4.515','Primary study showing preparation-dependent kinetics and thermal stability of yeast catalase.'),
 ('4','Science Buddies. Enzyme-Catalyzed Reactions: What Affects Their Rates?','https://www.sciencebuddies.org/science-fair-projects/project-ideas/BioChem_p011/biotechnology-techniques/enzyme-catalyzed-reactions-what-affects-their-rates','Original educational protocol for potato extract and an indirect paper-rise assay; revised here.'),
 ('5','Vernier. Testing Catalase Activity (Gas Pressure), Experiment 6B.','https://www.vernier.com/experiment/bio-i-6b_testing-catalase-activity-gas-pressure/','Educational precedent for pressure measurement and early-slope analysis; quantities here differ.'),
 ('6','Missouri Poison Center. 5 Tips for Cleaning &amp; Disinfecting Safely (2020).','https://missouripoisoncenter.org/5-tips-for-cleaning-disinfecting-safely/','Explains why peroxide and vinegar should not be mixed.'),
 ('7','Bosch Sensortec. BMP280 Data Sheet, revision 1.26 (October 2021).','https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp280-ds001.pdf','Manufacturer pressure range and package specification. Pressure rating is not chemical compatibility.'),
]
for num,title,url,note in refs:
    p(f'<b>[{num}] {title}</b><br/><a href="{url}" color="#087e86">Open source ↗</a> &nbsp; {note}','small')
h('Authorship and illustration provenance')
p('Laboratory concept and original design: <b>Randall S. Young</b>. Edition 2 and the two source illustrations were supplied by the author, who described development through Gemini and Claude. Edition 3 was prepared with ChatGPT assistance for scientific critique, recalculation, editing, illustration adaptation, and layout. The artwork is conceptual; none of it is an experimental micrograph or measured result. The original edition remains the source record.','small')
h('Suggested first implementation')
p('Run Method A with raw potato, heated potato, yeast, and a reagent blank. Record actual outcomes, including anything unexpected. Next, pilot Method B with one extract and its heated control. Use Method C only after the sensor, gas volume, sealing, thermal behavior, and pressure limits are documented. This creates a useful record of how the teaching protocol performs in practice.','small')
box('<b>ATLAS connection:</b> Use this guide as the experimental entry point to the existing Catalase Open Lab, then link observations to sequence and structure questions. A kitchen assay supplies a testable phenomenon; comparative genomics supplies a different kind of evidence.')

class NumberedCanvas(canvas.Canvas):
    def __init__(self,*args,**kw):super().__init__(*args,**kw);self.saved=[]
    def showPage(self):self.saved.append(dict(self.__dict__));self._startPage()
    def save(self):
        total=len(self.saved)
        for st in self.saved:
            self.__dict__.update(st)
            self.setStrokeColor(LINE);self.setLineWidth(.5);self.line(42,38,570,38)
            self.setFont('Body',7.4);self.setFillColor(colors.HexColor('#56717c'))
            self.drawString(42,25,'Catalase in the Kitchen | Edition 3 | Randall S. Young')
            self.drawRightString(570,25,f'{self._pageNumber} / {total}')
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

OUT.parent.mkdir(parents=True,exist_ok=True)
doc=SimpleDocTemplate(str(OUT),pagesize=(612,792),rightMargin=42,leftMargin=42,topMargin=36,bottomMargin=51,
    title='Catalase in the Kitchen - Lab Guide, Edition 3',author='Randall S. Young',subject='Reviewed illustrated laboratory guide: foam, floating disks, and pressure; critical review included')
doc.build(story,canvasmaker=NumberedCanvas)
print(OUT)
