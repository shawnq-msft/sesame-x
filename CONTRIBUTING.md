# 修改和复现

在仓库根目录运行，Python 3.10+、Pillow（本次用 13.0.0）、GNU Unifont、C++ 编译器。字体路径不同可设 `FONT` 指向支持中文的字体。请先将实际检查记录另存，生成脚本会覆盖空表和图纸。

```sh
python3 -m pip install Pillow==13.0.0
python3 hardware/R15d/check.py
python3 hardware/R15d/back.py
python3 tools/verify.py
```

`check.py` 读取正面照片与固件头，输出标注与分组表。`back.py` 使用旧排母相对位置和新照片投影，生成三张图与逐段表。变更引脚时同步修改生成器、头文件、核线说明和检查规则，不直接修 PNG。换插向或 PCB 时建新版本目录，保留上一代与变更原因。配置和图片有改动时检查 Git 差异，核对左右镜像、禁接线、焊盘极性与软硬件版本。

机械件重建见 [R11](mechanical/R11/README.md)。固件包独立于设计包，详见 [发布文档](firmware/README.md)。提交实测问题时附板号、提交、端点、预期和实际、仪器及复现步骤，删除个人和设备信息。
