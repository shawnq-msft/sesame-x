from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv,re,zipfile,math
D=Path(__file__).resolve().parent;B=D;P={};dark='#173346';teal='#007867';blue='#2456b4';orange='#bd500b';red='#bb2442';grey='#667788';violet='#8444ab';S=[]
for h,f,n in list(csv.reader((B/'header-reference.csv').open(encoding='utf-8-sig')))[1:]:
 if f.startswith('ESP '):
  c,r=map(int,re.findall(r'\d+',h));P['E'+n]=(164 if c==1 else 764,505+56*(20-r))
for pref,x,y,dy,names in [('IMU',644,700,56,'VCC GND SCL SDA EDA ECL AD0 INT NCS FSYNC'),('OLED',947,255,56,'3V3 GND SCL SDA'),('MIC',947,595,56,'VDD GND L/R WS SCK SD')]:
 for i,n in enumerate(names.split()):P[pref+'.'+n]=(x,y+i*dy)
for i,n in enumerate('Vin GND SD GAIN DIN BCLK LRC'.split()):P['AMP.'+n]=(280+i*60,578)
for j in range(1,9):
 for i,n in enumerate(['PWM','5V','G']):P[f'J{j}.'+n]=(826+60*i,1055+(8-j)*56)
P.update({'3V3+':(332,1420),'3V3−':(490,1420),'5V+':(886,1580),'5V−':(946,1580)})
def txt(x,y,s,k=24,c=dark,a='lm'):
 f=ImageFont.truetype(__import__('os').getenv('FONT','/usr/share/fonts/opentype/unifont/unifont.otf'),k);bb=d.textbbox((x,y),s,font=f,anchor=a);assert 0<=bb[0] and bb[2]<1890 and bb[3]<1780,(s,bb);d.text((x,y),s,font=f,fill=c,anchor=a)
def box(b,s,x,y):d.rounded_rectangle(b,12,'#e3ecef','#9eb2bf',2);txt(x,y,s,21,grey,'mm')
def wire(n,a,b,col,*via,hold=False):
 path=[P[a],*via,P[b]];R.append((n,a,b,col,path,hold));S.append([fn,n,a,b,'暂不接' if hold else '待核'])
def page(num,title):
 global im,d,R,fn;fn=num;R=[];im=Image.new('RGB',(1890,1780),'#f4f7f8');d=ImageDraw.Draw(im);txt(48,60,'R15d-B   /   '+num+'     '+title,43);txt(48,126,'从正面左右翻板，功放端仍在上。灰框是正面器件投影；彩点才接线，跨线不焊。非实拍背面。',27)
 d.rounded_rectangle((105,199,994,1680),20,'white','#819ea6',3)
 box((240,245,677,615),'MAX98357A    /    扬声器端 ↑',458,316);box((296,658,681,1242),'IMU',436,995);box((251,1280,690,1520),'逻辑电源分支示意 · 非黑板端子',470,1332)
 for x in [164,764]:box((x-22,479,x+22,1596),'',x,480)
 for y,end,s in [(255,423,'OLED'),(595,875,'MIC')]:box((922,y-25,973,end+25),'',945,y);txt(943,y-53,s,23,grey,'mm')
 box((803,1027,972,1474),'',808,1040)
 for x,s in [(826,'白 S'),(886,'红 +'),(946,'黑 −')]:txt(x,1000,s,20,grey,'mm')
 for j in range(8):txt(1012,1055+j*56,'J'+str(8-j),22,grey)
 for a,(x,y) in P.items():
  d.ellipse((x-7,y-7,x+7,y+7),'white','#889ba5',2)
  if a.startswith('AMP'):txt(x,535,a[4:],20,dark,'mm')
  if a.startswith('IMU'):txt(x-21,y,a[4:],19,grey,'rm')
  if a.startswith(('OLED','MIC')):txt(x+35,y,a.split('.')[1]+'?',20,grey)
  if a.startswith('E'):txt(x-32 if x==164 else x-29,y,a[1:].replace('IO',''),18,grey,'rm')
 txt(124,230,'B 面',20,grey);txt(1090,223,'焊点对照   /   目标连接',32)
def end(notes):
 for n,a,b,c,path,h in R:
  if h:
   for p,q in zip(path,path[1:]):
    k=max(1,int(math.dist(p,q)/19));d.line([p,q],'white',8)
    for i in range(k):d.line([tuple(x+(y-x)*t/k for x,y in zip(p,q)) for t in (i,i+.55)],c,4)
  else:d.line(path,'white',10);d.line(path,c,5)
 for i,(n,a,b,c,path,h) in enumerate(R):
  for x,y in (path[0],path[-1]):d.ellipse((x-9,y-9,x+9,y+9),'white' if h else c,c if h else 'white',3)
  txt(1090,294+i*54,f'{n}    {a}  —  {b}'+('  暂不接' if h else ''),25,c)
 for i,s in enumerate(notes):txt(1090,1020+i*60,s,24,red if i==0 else dark)
 txt(52,1732,'排母为 R15b 插向假设：E = ESP 排母，数字 = GPIO。请用主板丝印和通断核实，勿按示意图数孔。',25,grey);im.save(D/(fn+'.png'));Image.open(D/(fn+'.png')).verify()
page('B1','八路舵机  ·  PWM 与两条连续母线')
for j,g in enumerate([1,2,42,41,40,39,38,48],1):wire('PWM','EIO'+str(g),'J%d.PWM'%j,teal if j%2 else blue)
for a,n,c in [('5V+','5V',red),('5V−','G',dark)]:
 wire('母线',a,'J1.'+n,c)
 for j in range(1,8):R.append(('','J%d.%s'%(j,n),'J%d.%s'%(j+1,n),c,[P['J%d.%s'%(k,n)] for k in (j,j+1)],False));S.append([fn,n,R[-1][1],R[-1][2],'待核'])
# compress repetitive bus table while retaining all pad dots
old=R[:8];
for n,a,b,c,path,h in R[8:]:
 d.line(path,c,7)
 for x,y in path:d.ellipse((x-9,y-9,x+9,y+9),c,'white',2)
R=old;txt(1090,789,'红列：Mini560 OUT+ → J1–J8 中针',26,red);txt(1090,856,'黑列：Mini560 OUT− → J1–J8 外针',26);txt(867,1627,'5V+     回流',22);end(['先核对最上 J8 → IO48、最下 J1 → IO1。','右侧三列从左到右：白、红、黑（待测）。','连续八行，没有原方案的中间空行。','正负各一根连续粗线，回流不经主控。','底部两点是模块短尾示意，不是指定焊孔。','确认舵机允许 5V；不并 1000µF。','IO19 / 20 留给 USB，均不接线。'])
page('B2','IMU、OLED、功放与麦克风  ·  信号线')
for a,b,c,x in [('EIO3','SDA',blue,205),('EIO14','SCL',teal,225)]:
 wire(b,a,'IMU.'+b,c,(x,P[a][1]+20),(x,P['IMU.'+b][1]-20));wire(b,a,'OLED.'+b,c,(x-12,P[a][1]-30),(x-12,P['OLED.'+b][1]-8))
for a,b,m,c,x in [('EIO21','LRC','WS',orange,844),('EIO47','BCLK','SCK',violet,864)]:
 wire(m,a,'AMP.'+b,c);wire(m,a,'MIC.'+m,c,(x,P[a][1]+15),(x,P['MIC.'+m][1]-10))
wire('音频','EIO43','AMP.DIN',red,(698,1510),(698,659),hold=True);wire('音频','EIO44','MIC.SD',red,(794,1470),(794,935),hold=True)
end(['红虚线暂不焊：先排除 UART0 桥争用。','OLED、MIC 的 ? 表示候选顺序，未实测。','白座须逐脚测到线束另一端，不按颜色猜。','功放 SD 是关断 / 模式脚，不是 MIC SD。','GAIN、SD 先核默认偏置；喇叭仅接 OUT±。','IMU 仅画 VCC、GND、SCL、SDA 四线。','图示为分组飞线，不代表已核实背面通断。'])
page('B3','3.3V 与逻辑地  ·  独立分支')
for a,b,c,n in [('3V3+','E3V3',red,0),('3V3−','EGND',dark,1)]:
 wire('ESP',a,b,c,*([(675,1540),(675,475)] if n else [(260,1540)]));wire('功放',a,'AMP.'+('GND' if n else 'Vin'),c,(246+n*22,1250),(246+n*22,644));wire('IMU',a,'IMU.'+('GND' if n else 'VCC'),c,(523+n*22,1180),(523+n*22,764+n*32));
 for i,k in enumerate(['MIC','OLED']):
  dest=k+'.'+('GND' if n else ('VDD' if not i else '3V3'));u=414+22*n+44*i;wire(k,a,dest,c,(u,1250),(u,455 if not i else 363),(830+25*n,P[dest][1]-18))
wire('左声道','MIC.GND','MIC.L/R',dark);txt(332,1462,'3V3+',22,red,'mm');txt(490,1462,'GND',22,dark,'mm');end(['下方两点是分线点，不对应黑板四角。','确认降压输出为 3.3V 后才接主控。','优先测功放 Vin；背视最左，紧邻 GND。','逻辑与舵机分开回流，电源侧共地。','不接 ESP 5V；未核反灌前不同时接 USB。','底座 2S 保护输出经保险、开关并供两路。','必须先拔电池、USB 和主控再测通断。'])
assert len(S)==45 and not any('EIO19' in s or 'EIO20' in s for s in S)
with (D/'back.csv').open('w',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(['图','组','端1','端2','状态']);w.writerows(S)
