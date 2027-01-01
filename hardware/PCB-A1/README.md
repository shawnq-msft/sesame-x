# Sesame X · PCB-A1 裸芯片主板评审

**禁止投板、接电池或试充。** 这是独立于 [R15d](../../README.md) 和 [PCB-P0](../PCB-P0/README.md) 的设计研究，不替换现有硬件。为评估减少模组的方案，本版采用 ESP32-S3R8、外接 16 MB Flash 和板载 PCA9685。八路舵机不再由 MCU 直接输出 PWM，不能使用 R15d 的 `servo_pins.h`。尺寸和孔位也不同，未确认适配 R11 托架。

[原理图 PDF](Sesame.pdf) · [顶层](Top.svg) · [底层镜像](Bottom.svg) · [装配图](Placement.svg) · [裸板 STEP](Sesame-A1.step) · [引脚](Pins.csv) · [五套候选 BOM](BOM-5.csv) · [走线统计](Routes.csv)

用 KiCad 10 打开 [Sesame.kicad_pro](Sesame.kicad_pro)，保留本目录下的符号、封装及库表。四层，86 × 64 × 1.6 mm，四个 Ø2.2 mm 安装孔中心距相邻板边各 4 mm。STEP 不含器件及排线空间。嘉立创 EDA 导入未验证。CSV 仅供核对，不是生产文件。

## 2027-01-01 评审

KiCad 10.0.9 复核原理图、电路板重新覆铜、全部走线错误和图板一致性：无 ERC/DRC 报告项，无断网或图板差异。157 个原理图器件，571 个逻辑引脚（含 47 个未用脚），107 个已命名网络。自建符号使用无源引脚，ERC 不能验证驱动冲突、工作电压和功能。没有实物测试。

|投板阻断项|依据及下一步|
|---|---|
|电池和充电|F1、R22 均禁贴，不能短接。F1 仅断开主正极，J4 中点仍有路径，J3、J4 均不得接电池。BQ25887 不替代独立 2S 保护。须确认带保护电池的中点和 NTC，验证错序、断线、端口总限流、终止和热保护。|
|舵机电源|J5–J8 和 J9–J12 分属 V5A、V5B，板边向内为地、5 V、PWM。USB 经 Q1 拉低 RUN，不锁存。须实测插拔、复位、堵转、再生电流、压降和温升，核定保险和开关。不能按两颗芯片标称电流相加选电池。|
|回流与高速信号|In1.Cu 和 In2.Cu 分别有 217、236 段非地且非 3V3 的走线，并非完整参考平面。USB_DM/DP 串阻至芯片分别为 33.592/40.281 mm；XTN 有两次换层。按实际叠层重排 USB 差分、晶振、射频匹配及功率开关环路，核查连续回流。|
|封装与排线|U9 MAX98357A 的中心焊盘为 1.70 × 1.70 mm，而 KiCad 10 的同名参考符号指向 1.23 × 1.23 mm。需按订货号及原厂焊盘图裁定，不能直接套换。另需复核 U5/U6 自定义 RPA 焊盘、J14 摄像头与 J15 OLED 实际排线方向、供电、脚序及高度。|

## 复现

仓库根目录执行 `python hardware/PCB-A1/verify.py`，依赖 Python 3.10+ 和 PATH 中的 `kicad-cli` 10，也可将其路径作为第一个参数。脚本从工程重新导出临时网表，核对引脚、舵机分组和禁贴项。`python tools/verify.py` 另行检查 R15d 和仓库链接。

参考：[乐鑫硬件设计](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) · [TI 充电芯片](https://www.ti.com/product/BQ25887) · [TI 降压芯片](https://www.ti.com/product/TPS56837) · [ADI 功放](https://www.analog.com/en/products/max98357a.html)。标准封装来源于 [KiCad Libraries](https://www.kicad.org/libraries/license/)，按其 CC BY-SA 4.0 及例外条款使用；本地副本包含丝印和字段调整，RPA0010A 为按 TI 参考尺寸绘制的候选封装。
