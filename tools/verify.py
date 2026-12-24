from pathlib import Path
import csv,re,subprocess
from PIL import Image
root=Path(__file__).resolve().parents[1];h=root/'hardware/R15d'
def rows(n):return list(csv.reader((h/n).open(encoding='utf-8-sig')))[1:]
r=rows('back.csv');assert len(r)==45 and len(rows('probe.csv'))==20
assert {(a,b) for _,_,a,b,s in r if s=='暂不接'}=={('EIO43','AMP.DIN'),('EIO44','MIC.SD')}
edges={(a,b) for _,_,a,b,s in r if s=='待核'};assert len(edges)==43
pins=list(map(int,re.search(r'\{([^}]+)',(root/'firmware/servo_pins.h').read_text())[1].split(',')));assert pins==[1,2,42,41,40,39,38,48]
expected={(f'EIO{g}',f'J{i}.PWM') for i,g in enumerate(pins,1)}
for rail,first in [('G','5V−'),('5V','5V+')]:
    for j in range(1,9):
        nxt=f'J{j}.{rail}';expected.add((first,nxt));first=nxt
for a,ends in {'EIO3':'IMU.SDA OLED.SDA','EIO14':'IMU.SCL OLED.SCL','EIO21':'AMP.LRC MIC.WS','EIO47':'AMP.BCLK MIC.SCK','3V3+':'E3V3 AMP.Vin IMU.VCC MIC.VDD OLED.3V3','3V3−':'EGND AMP.GND IMU.GND MIC.GND OLED.GND','MIC.GND':'MIC.L/R'}.items():
    expected.update((a,b) for b in ends.split())
assert edges==expected,edges^expected
for p in root.rglob('*.md'):
    for url in re.findall(r'\]\(([^)]+)\)|src="([^"]+)"',p.read_text()):
        u=''.join(url)
        if not u.startswith(('https://','http://','#')):assert (p.parent/u).exists(),(p,u)
for p in root.rglob('*'):
    if p.suffix in ['.jpg','.png']:Image.open(p).verify()
subprocess.run(['g++','-std=c++17','-I',str(root/'firmware'),'-x','c++','-fsyntax-only','-'],input='#include "servo_pins.h"\nstatic_assert(sizeof(SERVO_GPIO)/sizeof(int)==8);',text=True,check=True)
print('PASS: 43 targets + 2 holds, 20 probe groups, header, local links and image integrity. No hardware tested.')
