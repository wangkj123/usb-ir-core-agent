# N32S032 国密算法开发板与加密红外串口设计助手

#嘉立创EDA AI生态热身赛

**立项复审入口**　交付 Codex Agent Skill 及只读接线核验脚本。用 N32S032 四页工程和独立 Type-C 555 呼吸灯工程各验证正常、错接、缺少装配配置三种情况。[物理脚号、规则来源和复现命令](docs/interface-acceptance.md) · [六项运行结果](evidence/interface-review.json)

用同一块 N32S032 USB 核心板做国密算法二次开发、加密红外串口和嵌入式核心板。开发者可从 USB CDC 虚拟串口或 3.3 V UART 使用同一套开发接口。设计助手读取嘉立创 EDA 工程，按 USB 直插、杜邦线、排针或载板焊装生成接线表，并把实际引脚与开发包示例对应起来。

## 立项目标

从嘉立创 EDA 工程提取板上接口和引脚网络，按装配方式生成接线清单，核对红外发射限流、指示灯和启动跳线，给出可复查的器件和引脚。配套公开运行案例展示正常配置、条件变化与错误定位。

产品目标包括加密红外无线串口、密码算法实验及嵌入式核心板。设计数据检查、协议软件验证和实物结果分别留证。

![嘉立创 EDA 导出的 N32S032 核心板 3D 预览](media/board-3d.png)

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

每例应返回 `case_passed: true`。原始 JSON、各装配方式 CSV 和 CLI 格式检查结果位于 [evidence](evidence)。[观看或下载 2 分 11 秒演示](media/demo.mp4)

[浏览器播放演示并查看参赛简介](https://wangkj123.github.io/usb-ir-core-agent/)

视频重放了 Core 页排版和连线、PCB 两网自动布线、3D 预览及 `$usb-ir-core`。编辑器重开 Core 页仍读到 61 组导线。PCB 演示副本的 DRC 由 7 项降到 3 项，剩余间距问题需处理后才能用于制板。[新版 Core 页](media/core-schematic.png) · [重放步骤](docs/replay.md)

## 国密算法开发包

`gm_sdk.py` 提供 Python 调用接口、命令行、USB CDC/UART 共用的串口传输层和主机参考端点。可先在电脑上生成 SM3 摘要、调用随机数接口，或把串口字节封装为 SM4-GCM 加密帧，经模拟红外链路验证收发。

```console
python gm_sdk.py --reference info
python gm_sdk.py --reference sm3 616263
python gm_sdk.py --reference ir_send 004952ff
```

板端固件实现约定接口后即可把 `--reference` 换成 `--port` 加相应设备名。接口说明包含帧格式、命令、接线和真板验收清单。[开发包与板端协议](docs/sdk.md)

## 在嘉立创 EDA 和 AI 宿主中使用

在嘉立创 EDA 专业版打开 `hardware/usb-ir-core/USB-IR-Core.eprj3`，保留它旁边的 `sch` 和 `pcb` 目录。评委可从仓库根目录启动 Codex 后调用 `$usb-ir-core`，也可单独安装 ZIP。Skill 调用程序，再用工程返回的位号与网络回答。[Skill 下载](downloads/usb-ir-core-skill.zip) · [安装和复现](docs/agent-skill.md)

```console
python coreboard.py --mode solder --cli "嘉立创EDA专业版可执行文件的完整路径"
```

本次使用嘉立创 EDA CLI `4.1.128.eafc08c8`。官方格式检查采用旧工程兼容模式，得到 0 个错误、52 条警告。四页原理图指纹、冻结网表和 PCB 焊盘网络同时参与核对。变更原理图后，应重新导出并评审核对表。原理图指纹对文字和排版修改也会触发复核。

## 设计与样板验收

红外发射支路为 GPIO6、R26（220 Ω，C22962）与两只串联发射管 D2、D3。GPIO25 通过 R27（1 kΩ，C11702）驱动独立指示灯。JP1 的 1、2 脚仍需补线。板级验收需要双板无线收发、测量接收距离和误码率，并验证焊接版的机械强度。主机端 SM4-GCM 演示要求每个方向、每个新会话独立生成密钥，尚待实现握手和板端固件集成。

[立项目标与验收表](docs/acceptance.md) · [报名和视频发布文案](docs/submission.md) · [CLI 热身练习](practice/README.md) · [授权说明](LICENSE.md)
