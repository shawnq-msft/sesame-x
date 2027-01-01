# Sesame X · ESP32-S3 四足机器人

**硬件 R15d · 双面万能板原型，待逐线实测。** 8 路直驱舵机、摄像头、六轴姿态、OLED、I²S 录放音，2S 电池与可拆载板。这里记录的是设计意图和维护方法，未发布可烧录固件，也不是可投产的 PCB。

[实物正面](hardware/R15d/front.jpg) · [接线与供电](docs/hardware.md) · [核线与排障](docs/service.md) · [固件开发与发布](firmware/README.md) · [版本沿革](archive/README.md)

![实物正面与端点核对](hardware/R15d/01-photo.png)

**机械参考：R11 独立托架**（左装配、右爆炸；不含外壳与电子件，未确认适配 R15d）。

<img src="mechanical/R11/assembled.png" width="48%" alt="托架装配"> <img src="mechanical/R11/exploded.png" width="48%" alt="托架爆炸">

## 单机 BOM · 原型选型，不是采购放行

|数量|器件|选型和配套|
|---:|---|---|
|1 套|ESP32-S3 相机开发板 + 相机及匹配 FPC|两排 20 位排母，核实具体硬件版本、天线净空、相机占脚、PSRAM 与 USB 桥|
|1|双面万能板|按实物孔距、跨距和壳内高度确认；另备绝缘片及线束固定件|
|8|舵机|需确认支持 5V 和 3.3V 控制；8 组舵盘与紧固件，连续 3×8 针配 8 个三孔插头，实测外壳间距|
|各 1|Mini560 固定 5V；独立 3.3V 降压|前者供舵机，后者供逻辑和功放；**1000µF 默认不装**|
|1 套|2S 电池、匹配保护及 USB-C 平衡充电板|底座固定；保险、带防反插对插的 J_BAT、配套负载开关及干接点开关 J_SW 各 1；额定值待测|
|各 1|IMU、OLED|MPU-9250/6500 丝印不保证芯片型号；屏用 I²C，4P 座与配套线束|
|各 1|MAX98357A、扬声器、I²S MIC|匹配阻抗与功率，喇叭双线；麦克风 6P 座与配套线束|
|1 套|信号线、电源线、热缩管|跨壳用多股软线；大电流正负线均按峰值、温升和压降选型|
|可选|R11 托架本体、上框各 1，M2×4 候选螺钉 4 颗|[图纸与独立 FreeCAD 源码](mechanical/R11/README.md)，实测后再打印|

## 当前图纸

功放端朝上，**左右翻板**看背面，舵机座在右。B1–B3 是同一个焊面的不同线组；圆点是目标端点。示意排母不是钻孔坐标。红色虚线不接。

|舵机和母线|外设信号|逻辑供电|
|---|---|---|
|[![B1](hardware/R15d/B1.png)](hardware/R15d/B1.png)|[![B2](hardware/R15d/B2.png)](hardware/R15d/B2.png)|[![B3](hardware/R15d/B3.png)](hardware/R15d/B3.png)|

[45 段目标连线，含 2 段禁接](hardware/R15d/back.csv) · [20 项分组检查表](hardware/R15d/probe.csv) · [断电核线图](hardware/R15d/02-check.png) · [下载版本](https://github.com/shawnq-msft/sesame-x/releases)

**先读**：背面为推导图，不是背面照片。主控、舵机、白座、功放 Vin、降压极性及电池保护均未完成实测。GPIO19/20 保留原生 USB，43/44 数据线待确认 UART 桥隔离。不可照旧图接线。

## 开发入口

- [硬件维护及升级路线](docs/service.md)：测量记录、故障定位、四脚触地和换版规则。
- [固件目录](firmware/README.md)：候选引脚头文件、构建验收和 GitHub Release 约定。首次 `hw-` 发布只含设计资料。
- [PCB-P0](hardware/PCB-P0/README.md)：邮票模组版的早期架构研究，独立于双排母板；无 Gerber 或贴片文件。
- [PCB-A1](hardware/PCB-A1/README.md)：ESP32-S3R8 裸芯片四层板评审稿，使用独立引脚表和 PCA9685。禁止投板、接电池或试充，不适用 R15d 固件。
- [贡献与重绘](CONTRIBUTING.md)：本地运行 `python3 tools/verify.py`，检查的是设计数据，不是实物。

参考项目：[sesame-robot，固定研究版本](https://github.com/dorianborian/sesame-robot/tree/449ad1e237fa419f575ea1bb183716134e02310c)。未将其原厂模型或固件当作本项目发布。公开可读不代表第三方素材获重新许可。
