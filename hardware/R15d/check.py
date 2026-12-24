from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv,re,zipfile
D=Path(__file__).resolve().parent;B=D;g=list(map(int,re.search(r'\{([^}]+)',(D.parents[1]/'firmware/servo_pins.h').read_text())[1].split(',')));assert len(set(g))==8 and g[5:7]==[39,38]
photo=Image.open(D/'front.jpg').convert('RGB');navy='#163849';teal='#00736a';red='#b63c20';blue='#28549d';gray='#596b76';gold='#965a0f'
def text(x,y,s,k=26,c=navy,a='lt'):
 f=ImageFont.truetype(__import__('os').getenv('FONT','/usr/share/fonts/opentype/unifont/unifont.otf'),k);b=d.textbbox((x,y),s,font=f,anchor=a);assert b[2]<1780 and b[3]<1440,(s,b);d.text((x,y),s,fill=c,font=f,anchor=a)
def start(title,sub):
 global im,d;im=Image.new('RGB',(1780,1440),'#eff4f6');d=ImageDraw.Draw(im);text(46,32,title,44);text(48,102,sub,25,gray)
def box(x,y,w,h,c=navy):d.rounded_rectangle((x,y,x+w,y+h),15,'white',c,2)
def save(n):im.save(D/n);Image.open(D/n).verify()
start('Sesame X   /   R15d     实物正面核线','保持来图方向：绿色扬声器端子在上，舵机排针在左下。编号标区域，不指示插座第 1 脚。')
im.paste(photo.resize((900,1200)),(12,165));
for i,(x,y) in enumerate([(145,435),(145,690),(145,1020),(728,488),(701,801),(750,1150)],1):
 col=red if i==4 else navy;d.ellipse((x-23,y-23,x+23,y+23),col,'white',3);text(x,y,str(i),32,'white','mm')
for i,(title,s1,s2) in enumerate([('01   上白座  /  4P · 拟接 OLED','核对 SDA、SCL、GND、3V3 四线。','插座朝向已变，勿按旧孔号直接插屏。'),('02   下白座  /  6P · 拟接 MIC','核对 SD、SCK、WS、L/R、GND、VDD。','这是信号清单，不是已确认的上下针序。'),('03   舵机  /  连续 8 行 × 3 列','左黑 / 中红 / 右白，目标为回流 / 5V / PWM。','中间无空行；逐行测白针，不能按颜色判通断。'),('04   MAX98357A  /  先查 Vin','左至右：LRC  BCLK  DIN  GAIN  SD  GND  Vin','最右 Vin 露出焊环，疑似空孔；先测至 3V3。'),('05   IMU  /  左边自上向下','VCC、GND、SCL、SDA；实物针列在左。','SCL 对 IO14，SDA 对 IO3；不要套旧图旋转。'),('06   黑色降压板  /  正面下方','可见右侧上 − 下 +；不能据此推断哪边是输出。','未确认型号和电压。另一块降压的位置不可见。')]):
 y=165+i*200;c=red if i in [3,5] else teal;box(936,y,800,180,c);text(962,y+20,title,31,c);text(962,y+80,s1);text(962,y+125,s2)
save('01-photo.png')
start('R15d   /   断电逐线核对图','图中线条表示应测的两端，不是已经看见的背面飞线。红色虚线为待定连接，不补焊。')
rows=[]
def link(y,a,b,c=blue,hold=False):
 x1=520;x2=755;text(77,y,a,26,c,'lm');text(780,y,b,26,c,'lm');
 for x in range(x1,x2,16 if hold else 250):d.line((x,y,min(x+(8 if hold else 250),x2),y),fill=c,width=4)
 for x in [x1,x2]:d.ellipse((x-5,y-5,x+5,y+5),c)
 rows.append([a,b,'暂不接' if hold else '目标，待测'])
box(46,166,1686,565);text(76,190,'01   /   主控与模块   ·   按实际丝印找端点，不按旧版排母孔号',30,teal)
for i,(a,b) in enumerate([('IO14  /  SCL','IMU SCL  +  OLED SCL'),('IO3   /  SDA','IMU SDA  +  OLED SDA'),('IO21  /  WS','功放 LRC  +  MIC WS'),('IO47  /  BCLK','功放 BCLK  +  MIC SCK'),('IO43  /  TX','功放 DIN   |   UART0 桥待核'),('IO44  /  RX','MIC SD     |   UART0 桥待核'),('功放 OUT+、OUT−','扬声器两端，各走一根；均不接地'),('逻辑地','MIC L/R（左声道方案，按麦克风型号核对）')]):link(272+i*53,a,b,red if i in [4,5] else blue,i in [4,5])
text(80,686,'功放 SD 是模式 / 关断脚，不接 MIC SD。GAIN 与 SD 先核模块默认偏置。IO19、20 保留 USB。',24,gray)
box(46,756,1686,288);text(76,779,'02   /   供电目标   ·   2S 受保护负载输出经保险、开关后并供两路降压',30,teal)
for i,(a,b) in enumerate([('3.3V buck  OUT+','ESP 3V3、功放 Vin、IMU VCC、OLED 和 MIC 电源'),('3.3V buck  OUT−','ESP、功放、IMU、OLED、MIC 的 GND'),('Mini560 5V  OUT+','舵机中列 × 8   |   不接 ESP 3V3'),('Mini560 5V  OUT−','舵机左列 × 8   |   回流单走，在电源侧共地')]):link(855+50*i,a,b,teal)
box(46,1070,1686,319);text(76,1094,'03   /   舵机白列   ·   沿用原通道号，按新照片方向倒序试对，非已测结果',30,teal)
for i,j in enumerate(range(8,0,-1)):
 x=79+i*204;box(x,1150,179,110,blue);text(x+90,1180,f'上数 {i+1}',23,gray,'mm');text(x+90,1228,f'J{j}  IO{g[j-1]}',26,blue,'mm');rows.append([f'白排上数{i+1}',f'J{j} IO{g[j-1]}','方向假设，逐行测'])
text(79,1290,'先测最上、最下白针是否分别到 IO48、IO1，再逐行核对；若不符，按实测重新编号。',25);text(79,1343,'电池和 USB 全拔，拔下主控和外设再测。先排除电源硬短路；Mini560 输出暂不并 1000µF。',24,red);save('02-check.png')
with (D/'probe.csv').open('w',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(['端点','核对目标','状态','实测记录']);w.writerows([*row,''] for row in rows)
