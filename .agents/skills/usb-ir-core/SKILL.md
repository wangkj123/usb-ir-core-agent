---
name: usb-ir-core
description: 核对嘉立创 EDA 的 N32S032 USB 红外核心板工程。用于 USB 直插、杜邦线 UART、排针和载板焊装的接线生成、设计变更检查，以及国密开发包与加密红外串口实验。
---

从本技能文件定位工具。独立安装包的工具和样板位于同目录的 `resources/`。在项目仓库内使用时，工具目录为 `.agents/skills/usb-ir-core/` 上三级的仓库根目录。将命令中的 `python` 替换为当前可用的 Python 3.11+ 启动方式。

## 接线与设计复核

将装配需求映射为 `usb`（直插）、`uart`（杜邦线）、`header`（排针）或 `solder`（载板焊装）。用户同时考虑两种方式时，分别运行并标出各自的供电和信号条件。

正式接线表使用 `interface_check.py --project PROJECT --board BOARD --variant VARIANT`。核心板的 `BOARD` 为 `n32s032`。第二个样例 `practice/BreathingLight/BreathingLight.eprj3` 的 `BOARD` 为 `breathing-light`，支持 `usb-charge` 和 `battery`。物理脚号和变体规则见工具目录的 `docs/interface-acceptance.md`。装配信息缺失时报告应补的参数。仅在 `ok` 为真时可追加 `--csv` 生成新接线表。

1. 在工具目录执行 `python coreboard.py --mode MODE` 检查随包工程。检查用户指定的工程时追加 `--project PROJECT`。本工具只以随包冻结的 N32S032 网表为验收基准。
2. 有嘉立创 EDA 专业版 CLI 时追加 `--cli EXE`，查看独立的格式校验结果。离线读取时 `format` 为空。报告注明实际执行的检查层次。
3. `ok` 为真时，从本次 `contacts` 和 `ir_resistors` 报告位号、TX/RX、供电与限流值。对样例可运行 `python cases.py solder --csv generated/solder.csv` 导出 CSV。焊装还需按载板图核对切线、镀孔和保留侧。
4. 发现 `issues` 时，报告实际与期望差异。保持源工程、参考网表和板卡设置。先由工程师复核原理图和网表，再更新基准。用 `python cases.py changed-sheet` 在临时副本复现拦截结果。

## 国密与加密红外实验

二次开发时结合工具目录下的 `docs/sdk.md`。安装 `requirements.txt` 依赖后，执行 `python gm_sdk.py --reference info` 确认参考端点，执行 `python gm_sdk.py --reference sm3 616263` 验证摘要，执行 `python gm_sdk.py --reference ir_send 004952ff` 验证模拟红外回读。需要测试篡改与重放时运行 `python cases.py secure-link`。

连接实板时由用户指定 USB CDC 或 UART 端口，并核对 `info` 返回的设备与协议。交付注明实际 `backend` 和 `path`、执行命令、结果和待测项。工程检测覆盖焊盘网络分配，铜线连续性、机械装配和供电运行需独立实测。软件红外结果对应模拟链路。
