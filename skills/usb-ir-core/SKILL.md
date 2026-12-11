---
name: usb-ir-core
description: 使用嘉立创 EDA 的 N32S032 核心板工程核对 USB、杜邦线、排针及焊装接线，并运行国密开发包与加密红外串口示例。
---

从本技能所在仓库根目录运行。将需求映射到 usb、uart、header 或 solder。若实际装配有歧义，可同时运行几种模式并列出各自的接线条件。

找到用户指定的 .eprj3 工程或使用随库 hardware/usb-ir-core 样例。执行 `python coreboard.py --mode MODE --project PROJECT --cli EXE`，其中 EXE 为官方嘉立创 EDA 专业版 CLI 的路径。可使用官方 easyeda-cli Skill 的探测脚本。离线读取工程时省略 --cli，输出中的 format 为空。中文答复必须依据本次运行的 contacts、issues 与 ir_resistors，报告 RC 值与位号，不用记忆填脚号。

固定网表代表 USB 板当前已审核的原理图版本。改设计后，先在 EDA 确认原理图和网表，再决定是否更新参考。异常时报告实际和期望网络，保留输入工程。切板方案核对保留侧供电、共地、TX/RX 三项；电气检查通过后仍须对照载板机械图。红外链路如需验证，运行 tests/test_coreboard.py 和 tests/test_secure_link.py，注明软件环回与实物光链路各自的证据。

生成对外报告时按本次输入记录工程和 CLI 版本，保留运行命令、结果与待测项。

二次开发任务先核对当前接线，再按 `docs/sdk.md` 调用共用接口。运行 `python gm_sdk.py --reference sm3 616263` 校验摘要，运行 `python gm_sdk.py --reference ir_send 004952ff` 验证模拟红外回读。连接实板时明确选择 USB CDC 或 UART 端口，并要求 `info` 返回匹配的设备与协议。报告引用本次 `backend` 和 `path`，说明各项在哪个端点执行。
