# 目标验收表

|立项目标|如何复核|本版结果|
|---|---|---|
|AI 宿主可调用工程核查 Skill|从仓库加载 `.agents/skills/usb-ir-core/SKILL.md`，也可解压 [独立 Skill 包](../downloads/usb-ir-core-skill.zip)，按 [评审用例](agent-skill.md) 调用 `$usb-ir-core`|OpenAI GPT-6 在 Codex 中读取解包后的 Skill、调用 EDA 工程核查和 SDK，并检查接线、图纸变化与红外模拟回读。|
|使用 EDA 原生工程|打开 `hardware/usb-ir-core/USB-IR-Core.eprj3`，核对 Core、Headers、IR-Receiver、IR-Emitter 与 USB-IR-Core PCB|官方 CLI 实际打开副本并列出四页和一块板。离线读取 34 个器件、138 个逻辑焊盘编号。|
|两块独立设计的接线放行|运行 `python replay/verify_interfaces.py`，核对已选装配、脚号错误、装配配置缺失三种输入|N32S032 四页工程与 Type-C 555 呼吸灯均通过。正常设计各输出一份 CSV，四个异常用例均没有生成接线表。|
|从工程获取阻值|核对 `evidence/usb.json` 和 PCB 内器件属性|R26 为 220 Ω，R27 为 1 kΩ。|
|处理需求改变和异常|执行六个 `cases.py` 案例及测试套件|四种装配模式均有结果。原理图变化、缺页或 USB 数据脚错误时抑制接线建议。解包后共 12 项自动测试通过。|
|验证加密串口帧的基本行为|执行 `python cases.py secure-link`|主机端单向 SM4-GCM 环回通过，正确处理篡改、重复帧和二进制载荷。|
|为应用开发者提供 USB 与 UART 共用的开发接口|以 `gm_sdk.py --reference` 执行 `info`、`sm3 616263` 和 `ir_send 004952ff`，运行 SDK 测试|SM3 已核对已知结果。串口适配层通过替身测试。加密帧经主机模拟接收端回读。板端命令与双板红外对接待验收。|
|让评委复现|按 README 运行并与 `evidence/` 比对|源码、工程、逐例结果、CSV、接口规范与演示视频随库交付。|

## 设计检查的边界

逻辑焊盘分配检查不计算铜线连续性。JP1 补线后应在编辑器执行全板 DRC。之后分别验证单路供电的电流、红外光链路、载板方向及半孔结构。当前证据覆盖设计数据与主机端协议。实物验收栏保留待测。

## AI 开发过程

本次以已有自有 USB 核心板为样例，新立项开发工程核查 Skill。依次完成 CLI 探测、工程隔离与重开、焊盘和器件值读取、原理图指纹核对、正反案例、验收及演示。工程输出由确定性程序生成。宿主实测采用 OpenAI GPT-6，其他模型兼容性待测。开发时间可从仓库真实提交历史核对。
