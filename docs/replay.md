# EDA 和 Agent 操作重放

在现有 Core 页源文件上运行 `replay/rebuild_core.py`，以分区样式生成新页面。脚本保留器件、出线、网络标签和供应商属性。`--layout-only` 输出用于视频中的器件与端口阶段。完整阶段恢复 61 组已审核导线。用嘉立创 EDA 专业版 4.1.128 打开并重开页面，仍读到 61 组导线。

```console
python replay/rebuild_core.py hardware/usb-ir-core/sch/USB-IR/Core.esch2 generated/Core-replay.esch2
```

在 PCB 副本中调用 `pcb_Document.startAutoRouting`，指定 `USB_VDD33` 与 `BOOT_STRAP`，保留已有铜线。使用 `getAutoJobStatus` 轮询到完成，保存后核对新增 10 段走线、2 个过孔。规则检查从 7 项降到 3 项，4 项未连通消除。剩余 3 项为原有位置的间距问题。视频的 PCB 布线来自演示副本，公开核心工程的 PCB 仍使用此前基线。

3D 图取自嘉立创 EDA 的原生预览，展示 USB 舌片、双排针与红外器件。视频采用实际编辑器画面和运行结果剪辑。[3D 图](../media/board-3d.png) · [Core 页](../media/core-schematic.png) · [结构化核对结果](../evidence/eda-replay.json)

从仓库启动 Codex，按 [评审用例](agent-skill.md) 调用 `$usb-ir-core`。视频依次展示提示词、接线生成、原理图漂移拦截、SM3 摘要和模拟红外结果。
