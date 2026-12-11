# 立项复审 · 只读接口核验与装配接线表

交付物是供 Codex 调用的 `$usb-ir-core` Agent Skill，执行入口为 `interface_check.py`。工具从嘉立创 EDA 文件夹工程入口 `.eprj3` 定位原理图 `.esch2` 和 PCB `.epcb2`，读取真实焊盘网络。审核过的人工装配约束存放在 `hardware/assembly-rules.json`，原理图指纹和参考网表用于检测设计变更。

## N32S032 Core

规则依据是工程的 Core、Headers、IR-Receiver、IR-Emitter 四页原理图与 PCB 的物理焊盘编号。USB 舌片以 J1 实际编号为准。UART 信号以排针焊盘为准。用户明确选择一种装配配置后才出表。

|配置|人工核对的设计脚号与条件|
|---|---|
|`usb` USB 直插|J1.1 = VBUS，J1.2 = USB D−，J1.3 = USB D+，J1.4 = GND。USB 单路供电。|
|`uart` 杜邦线|J2.8 为板端 TX 接外部 RX，J2.9 为板端 RX 接外部 TX，J3.14 为 5 V，J3.15 为地，J3.4 为 3.3 V 输出。信号为 3.3 V 逻辑。|
|`header` 双排针|串口和供电脚同 `uart`。两排各 15 位，间距 2.54 mm，实装时复核 1 脚方向。|
|`solder` 去 USB 后焊载板|保留 J2.8、J2.9、J3.14、J3.15。载板核对切口、半孔镀层和机械尺寸，电源仅接一路。|

## Breathing Light

第二块独立设计是 CLI 热身练习的 Type-C 充电 555 呼吸灯。规则依据是其独立 `design.json`、Power_and_light 原理图和 PCB1。USB 模块脚号与 N32S032 不同。

|配置|人工核对的设计脚号与条件|
|---|---|
|`usb-charge` USB 充电输入|J1.1 为地，J1.2 为 USB VBUS。其他接口脚在本主板设计中闲置。|
|`battery` 电池供电|J2.1 为带保护单节电池正极，J2.2 为负极。电池测试时断开 USB，并在实物核对线束极性。|

## 评审复现

```console
python interface_check.py --project hardware/usb-ir-core/USB-IR-Core.eprj3 --board n32s032 --variant solder --csv generated/core-solder.csv
python interface_check.py --project practice/BreathingLight/BreathingLight.eprj3 --board breathing-light --variant battery --csv generated/lamp-battery.csv
python replay/verify_interfaces.py
```

六项验收覆盖两板各自的正常、错接和装配资料缺失。正常设计生成接线 CSV。错接注入仅在临时副本，核心板报告 J2.8 期望 GPIO22 实际 GPIO23，呼吸灯报告 J2.1 期望 BAT 实际 GND。未指定装配时提示选择。两类异常均返回非零退出码、空接线结果，且不生成 CSV。[实际复现报告](../evidence/interface-review.json)

设计检查覆盖焊盘网络、原理图版本及接线约束。焊盘铜线连续性、机械和电源实测另做验收。SM3 与 SM4-GCM 的软件实验记录在 [开发包报告](../evidence/gm-sdk-run.json)，用于协议验证。
