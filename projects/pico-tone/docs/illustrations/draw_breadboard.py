from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / 'images' / 'breadboard-wiring.png'
OUT.parent.mkdir(parents=True, exist_ok=True)
S = 2
W, H = 1600, 1560
im = Image.new('RGB', (W*S, H*S), '#f3f5f8')
d = ImageDraw.Draw(im)
C = {'ink':'#182437', 'muted':'#58687a', 'orange':'#db7718', 'blue':'#2477ca',
     'red':'#da4141', 'black':'#263345', 'green':'#087a61'}

def box(rect, fill, outline=None, width=1, radius=0):
    r = tuple(round(v*S) for v in rect)
    if radius:
        d.rounded_rectangle(r, radius=radius*S, fill=fill, outline=outline, width=width*S)
    else:
        d.rectangle(r, fill=fill, outline=outline, width=width*S)

def line(points, fill, width=2):
    p = [(round(x*S),round(y*S)) for x,y in points]
    d.line(p, fill=fill, width=width*S, joint='curve')
    rr=width*S/2
    for x,y in (p[0],p[-1]):
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=fill)

def ellipse(rect, fill, outline=None, width=1):
    d.ellipse(tuple(round(v*S) for v in rect), fill=fill, outline=outline, width=width*S)

def text(x,y,value,size=22,fill=None,bold=False,anchor='la'):
    f=ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size*S)
    d.text((x*S,y*S), value, font=f, fill=fill or C['ink'], anchor=anchor)

def badge(x,y,n,color,r=18):
    ellipse((x-r,y-r,x+r,y+r),color)
    text(x,y,str(n),20,'white',True,anchor='mm')

cols = {'a':380,'b':400,'c':420,'d':440,'e':460,'f':520,'g':540,'h':560,'i':580,'j':600}
def ry(r): return 205+(r-1)*20
def point(hole):
    return cols[hole[0]], ry(int(hole[1:]))

text(64,37,'Direct wiring: Pico, resistor and piezo',38,bold=True)
text(66,94,'One breadboard  •  No jumper wires  •  Connect with USB unplugged',22,C['muted'])

# The terminal strips have 63 rows of 10 holes, and the unused rails have 200 holes.
box((276,170,716,1490),'#dce1e8',radius=18)
box((270,164,710,1484),'#fcfcfa','#cbd2db',2,16)
box((286,181,334,1464),'#f0f2f2',radius=6)
box((646,181,694,1464),'#f0f2f2',radius=6)
box((477,186,503,1460),'#e2e6e8',radius=6)
box((479,186,485,1460),'#d0d6da',radius=3)

for xx,co in [(294,C['red']),(326,C['blue']),(654,C['red']),(686,C['blue'])]:
    for y1,y2 in [(190,ry(30)+9),(ry(32)-9,1460)]:
        line([(xx,y1),(xx,y2)],co,2)
for xx,sign,co in [(300,'+',C['red']),(320,'−',C['blue']),(660,'+',C['red']),(680,'−',C['blue'])]:
    text(xx,167,sign,17,co,True,anchor='mm')

# Coloured strips indicate existing connections under the breadboard plastic.
net_rows={18:('#e3e8ee',C['black']),20:('#ffecd9',C['orange']),
          37:('#ffe3e3',C['red'])}
for r,(bg,co) in net_rows.items():
    box((370,ry(r)-9,470,ry(r)+9),bg,radius=8)
    line([(380,ry(r)),(460,ry(r))],co,3)

for label,x in cols.items():
    text(x,147,label,18,C['muted'],True,anchor='mm')
for r in range(1,64):
    y=ry(r)
    selected=r in net_rows
    co=net_rows[r][1] if selected else '#74808c'
    text(351,y,str(r),16 if selected else 12,co,selected,anchor='mm')
    text(629,y,str(r),16 if selected else 12,co,selected,anchor='mm')
    for x in cols.values():
        ellipse((x-4,y-4,x+4,y+4),'#c4cbd0')
        ellipse((x-2.8,y-2.8,x+2.8,y+2.8),'#56616d')

rail_rows=[2+6*g+j for g in range(10) for j in range(5)]
for r in rail_rows:
    for x in (300,320,660,680):
        y=ry(r)
        ellipse((x-3.3,y-3.3,x+3.3,y+3.3),'#b8c1c8')
        ellipse((x-2,y-2,x+2,y+2),'#6c7781')

# Simplified board outline; header centres are c and h, seven hole pitches apart.
body=(407,194,573,596)
box((411,198,577,600),'#c1c9ca',radius=9)
box(body,C['green'],'#075b4a',2,9)
for r in range(1,21):
    for x in (420,560):
        y=ry(r)
        ellipse((x-6,y-6,x+6,y+6),'#e0bb62')
        ellipse((x-3,y-3,x+3,y+3),'#b9c2c3')
        ellipse((x-1.5,y-1.5,x+1.5,y+1.5),'#34434d')

# USB socket points toward the free end of the board.
box((459,163,521,205),'#b8c3cb','#556676',2,4)
box((466,164,514,177),'#374757',radius=2)
box((471,167,509,173),'#171f29',radius=2)
line([(490,144),(490,157)],C['ink'],3)
line([(485,151),(490,157),(495,151)],C['ink'],3)
text(490,131,'USB',16,bold=True,anchor='mm')
text(490,247,'Pico 2 W',18,'white',True,anchor='mm')
box((452,285,528,360),'#273139','#152029',2,5)
text(490,315,'RP2350',14,'white',True,anchor='mm')
text(490,337,'processor',11,'#dbe4e9',anchor='mm')
box((448,407,543,489),'#cbd4d5','#96a6aa',2,4)
text(495,437,'wireless',13,'#354a50',True,anchor='mm')
text(495,459,'chip',13,'#354a50',anchor='mm')
text(438,ry(18),'GND',16,'white',True,anchor='lm')
text(438,ry(20),'GP15',16,'white',True,anchor='lm')
text(438,ry(1),'1',11,'white',anchor='lm')

# The resistor's own legs bridge b20 and b37; there is no bypass jumper.
x=cols['b']
line([(x,ry(20)),(x,ry(37))],'#87949d',3)
box((x-11,ry(27)-1,x+11,ry(29)+1),'#dfc794','#b59868',1,5)
for yy,co in [(ry(27)+5,'#f0ce35'),(ry(27)+14,'#8254b3'),(ry(27)+23,'#81502d'),(ry(27)+33,'#bca145')]:
    box((x-10,yy,x+10,yy+4),co)
for hole,co in [('b20',C['orange']),('b37',C['red'])]:
    xx,yy=point(hole)
    ellipse((xx-4,yy-4,xx+4,yy+4),co)
badge(449,ry(28),1,C['orange'],16)
box((474,ry(28)-20,620,ry(28)+40),'#fcfcfa',radius=6)
text(478,ry(28)-13,'470 Ω',22,bold=True)
text(478,ry(28)+14,'resistor',17,C['muted'])

# Only the piezo's attached wires connect a37 and a18 to the disc.
ellipse((62,582,218,738),'#e6c45d','#b89538',3)
ellipse((84,604,196,716),'#edf0e8','#c6cdbd',2)
piezo_paths=[([point('a37'),(240,ry(37)),(140,660)],C['red']),
             ([point('a18'),(240,ry(18)),(140,590)],C['black'])]
for pts,co in piezo_paths:
    line(pts,'white',12)
    line(pts,co,7)
    xx,yy=pts[0]
    ellipse((xx-5,yy-5,xx+5,yy+5),co,'white',1)
ellipse((134,654,146,666),'#b8bdc1','#66727a',1)
ellipse((134,584,146,596),'#a7adb3','#66727a',1)
text(100,770,'20 mm piezo',18,bold=True,anchor='mm')
text(100,802,'Two attached wires',14,C['muted'],anchor='mm')
badge(255,ry(37),2,C['red'],16)
badge(270,ry(18),3,C['black'],16)

# The same row numbers form isolated, five-hole groups on either side of the gap.
box((790,164,1530,664),'white','#d7dfe8',1,16)
text(825,188,'Direct connections',28,bold=True)
steps=[(1,260,C['orange'],'470 Ω resistor','One leg in b20; the other in b37','b20 shares the GP15 strip at Pico physical pin 20'),
       (2,375,C['red'],'One piezo wire','a37','a37 and b37 share the same internal metal strip'),
       (3,490,C['black'],'Other piezo wire','a18','a18 shares the GND strip at Pico physical pin 18')]
for n,y,co,title,connection,detail in steps:
    badge(833,y+10,n,co)
    text(869,y-15,title,23,bold=True)
    text(869,y+14,connection,23,co,True)
    text(869,y+45,detail,17,C['muted'])
text(824,630,'Assumption: Pico physical pin 1 starts in breadboard row 1.',18,C['muted'])
text(810,740,'The resistor connects directly to the GP15 row.',24,bold=True)
text(810,790,'The piezo uses its attached wires to reach row 37 and GND.',19,C['muted'])
text(810,830,'Resistor bands: yellow, violet, brown, gold.',20,C['muted'])
text(810,870,'Both resistor legs belong in different numbered rows.',20,C['muted'])

box((790,976,1530,1318),'white','#d7dfe8',1,16)
text(825,1000,'How a breadboard row connects',27,bold=True)
text(825,1044,'One metal strip connects a to e on the same row.',20,C['muted'])
yy=1123
left_x=[850+41*i for i in range(5)]
right_x=[1195+41*i for i in range(5)]
box((left_x[0]-13,yy-9,left_x[-1]+13,yy+9),'#ffd7d7',radius=9)
line([(left_x[0],yy),(left_x[-1],yy)],C['red'],6)
box((right_x[0]-13,yy-9,right_x[-1]+13,yy+9),'#e4e8ec',radius=9)
line([(right_x[0],yy),(right_x[-1],yy)],'#99a6b3',6)
for labels,xs,co in [('abcde',left_x,C['red']),('fghij',right_x,'#65788b')]:
    for lab,xx in zip(labels,xs):
        text(xx,yy-29,lab,19,co,True,anchor='mm')
        ellipse((xx-7,yy-7,xx+7,yy+7),'white',co,2)
box((1083,1082,1144,1160),'#e9edf1',radius=5)
text(1113,1100,'centre',13,C['muted'],anchor='mm')
text(1113,1121,'gap',15,C['muted'],anchor='mm')
text(825,1181,'a37 and b37 are connected inside the board.',21,bold=True)
text(825,1220,'The resistor bridges the separate strips in rows 20 and 37.',18,C['muted'])
text(825,1255,'The centre gap separates the left and right groups.',18,C['muted'])

text(800,1370,'Rows 38 to 63 are unused.',24,bold=True)
text(800,1415,'The side power rails are unused in this circuit.',20,C['muted'])
text(800,1450,'If your Pico starts on another row, shift the example rows',18,C['muted'])
text(800,1477,'by the same amount. GP15 and GND are the reference pins.',18,C['muted'])

# Coordinate checks keep the illustrated component ends on the intended groups.
assert cols['h']-cols['c']==7*20
assert point('b20')[1]==ry(20) and point('a18')[1]==ry(18)
assert point('b20')[1]!=point('b37')[1]
assert len(rail_rows)*4+63*10==830
im.save(OUT, optimize=True)
print(OUT)
