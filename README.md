# USB 红外加密串口多合一核心板设计助手

#嘉立创EDA AI生态热身赛

本项目将 N32S032 USB 核心板的真实设计约束交给 AI Agent 和可重复运行的工程检查程序。面向需要把同一块模块用于桌面调试、串口接线、插接和母板焊接的硬件开发者。

## 立项目标

从嘉立创 EDA 工程提取板上接口和引脚网络，按装配方式生成接线清单，核对红外发射限流、指示灯和启动跳线，给出可复查的器件和引脚。配套公开运行案例展示正常配置、条件变化与错误定位。

产品目标包括加密红外无线串口、密码算法实验及嵌入式核心板。设计数据检查、协议软件验证和实物结果分别留证。

![从本项目 PCB 文件提取的两层主要走线](media/copper.png)

## 五分钟复现

安装 Python 3.11 或更新版本。在仓库根目录执行以下命令。前五个设计案例仅需 Python 标准库，加密案例使用 requirements.txt 指定的 cryptography 版本。

```console
python -m pip install -r requirements.txt
python cases.py usb
python cases.py uart
python cases.py header
python cases.py solder --csv generated/solder.csv
python cases.py changed-sheet
python cases.py secure-link
python -m unittest discover -s tests -v
```

|案例|评委可核对的结果|
|---|---|
|USB 直插|J1 的 1 至 4 脚依次为 VBUS、USB_DM、USB_DP、GND。USB 单路供电。|
|杜邦线 UART|J2.8 为 GPIO22 / TX，接外部 RX。J2.9 为 GPIO23 / RX，接外部 TX。使用 3.3 V 逻辑并共地。|
|排针插接|两排各 15 位，2.54 mm 间距。按 1 脚识别安装方向。J3.14 接 5 V，J3.15 接地，J3.4 为 3.3 V 输出。|
|焊接到载板|生成 CSV 供载板设计复核。去掉 USB 舌片、沿排针中心切成半孔是待打样方案，需在制板前确认孔壁镀层、切线与保留侧走线。|
|原理图变化|程序更改临时副本的 Headers 页，识别该页指纹变化，返回空接线表。此用例的预期结果为成功拦截。|
|加密帧|随机生成单向会话密钥，正确收回二进制载荷，篡改与重放均被拒绝。发送和接收在主机内运行。|

每例应返回 `case_passed: true`。原始 JSON、各装配方式 CSV 和 CLI 格式检查结果位于 [evidence](evidence)。[观看或下载 56 秒演示](media/demo.mp4)

[浏览器播放演示并查看参赛简介](https://wangkj123.github.io/usb-ir-core-agent/)

## 在嘉立创 EDA 和 AI 宿主中使用

在嘉立创 EDA 专业版打开 `hardware/usb-ir-core/USB-IR-Core.eprj3`，保留它旁边的 `sch` 和 `pcb` 目录。使用支持本地 Skill 的 AI 宿主加载 `skills/usb-ir-core/SKILL.md`，从仓库根目录发出任务，例如“用这个工程核对去 USB 后的载板供电、串口与红外限流，生成接线表”。Skill 先调用程序，再用工程返回的位号与网络回答。可手动复现同一检查。

```console
python coreboard.py --mode solder --cli "嘉立创EDA专业版可执行文件的完整路径"
```

本次使用嘉立创 EDA CLI `4.1.128.eafc08c8`。官方格式检查采用旧工程兼容模式，得到 0 个错误、52 条警告。四页原理图指纹、冻结网表和 PCB 焊盘网络同时参与核对。变更原理图后，应重新导出并评审核对表。原理图指纹对文字和排版修改也会触发复核。

## 设计与样板验收

红外发射支路为 GPIO6、R26（220 Ω，C22962）与两只串联发射管 D2、D3。GPIO25 通过 R27（1 kΩ，C11702）驱动独立指示灯。JP1 的 1、2 脚仍需补线。板级验收需要双板无线收发、测量接收距离和误码率，并验证焊接版的机械强度。主机端 SM4-GCM 演示要求每个方向、每个新会话独立生成密钥，尚待实现握手和板端固件集成。

[立项目标与验收表](docs/acceptance.md) · [报名和视频发布文案](docs/submission.md) · [CLI 热身练习](practice/README.md) · [授权说明](LICENSE.md)
