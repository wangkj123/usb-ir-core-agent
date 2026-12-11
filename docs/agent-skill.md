# USB 红外核心板设计 Skill

参赛形式为 **AI Agent 赛道 · Agent Skill**。Skill 由 Codex 加载，读取用户的装配要求，调用脚本检查嘉立创 EDA 工程，再用本次工程结果回答。参赛样板为 N32S032 国密算法开发板与加密红外串口。

## 从仓库调用

在仓库根目录启动 Codex。在发给 Codex 的消息中选择 `$usb-ir-core`。仓库自带 `.agents/skills/usb-ir-core/SKILL.md`。需要运行密码示例时，在所用 Python 环境内安装 `requirements.txt`。

## 单独安装

解压 [Skill ZIP](../downloads/usb-ir-core-skill.zip)，将整个 `usb-ir-core` 目录放入评审项目的 `.agents/skills/`。目录同时包含 `SKILL.md` 和 `resources/`。在评审项目中启动 Codex 后选择 `$usb-ir-core`。嘉立创 EDA CLI 可用于附加格式校验。包内的离线工程核查可直接运行。

## 模型复现实例

|复制到 Codex 的提示词|脚本和预期证据|
|---|---|
|`$usb-ir-core 我要去掉 USB 舌片，把模块焊到母板。请核对必须保留的供电、地、TX/RX 和红外限流电阻。`|`python coreboard.py --mode solder` 返回 J2.8、J2.9、J3.14、J3.15 和 R26 220 Ω。切线及半孔为待实测项。|
|`$usb-ir-core 如果 Headers 原理图已和评审基线不同，能否继续发接线表？请用临时副本验证。`|`python cases.py changed-sheet` 返回 `case_passed=true`、`result.ok=false` 和空 `contacts`。|
|`$usb-ir-core 给 USB 和 UART 二次开发者跑一次摘要及加密红外二进制回读，注明本次链路是如何运行的。`|`python gm_sdk.py --reference info`、`python gm_sdk.py --reference sm3 616263`、`python gm_sdk.py --reference ir_send 004952ff`。通过 `host-reference` 端点计算摘要，模拟红外回读 `004952ff`。|

本次验证使用 OpenAI `gpt-6.2-sol`，运行于 Codex。实际命令、输出及运行条件见 [模型运行证据](../evidence/skill-run.json)。需要重新打包时在本仓库执行 `python package_skill.py --output downloads/usb-ir-core-skill.zip`。
