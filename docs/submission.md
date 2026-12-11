# 立项与视频发布资料

立项名称为 **USB 红外加密串口多合一核心板设计助手**。选择 AI Agent 赛道（Skill），模型厂商和版本填写 OpenAI GPT-6，运行宿主为 Codex。作品展示名称为 **N32S032 国密算法开发板与加密红外串口设计助手**。

**一句话介绍**　把 N32S032 做成可经 USB 或 UART 二次开发的国密算法开发板，并通过红外传输经过加密的串口数据。

**项目目标简述**　N32S032 核心板支持 USB 直插、杜邦线 UART、排针与载板焊装四种集成方式。开发包为 USB CDC 与 UART 提供同一份接口约定，打通上位机调用、SM3 摘要验证与 SM4-GCM 加密数据帧。红外场景演示将应用字节加密后交给接收端校验。AI Skill 读取嘉立创 EDA 工程，核对实际引脚及限流电阻，自动生成接线表，并拦截图纸与焊盘网络不一致的情况。当前演示使用主机参考端点，板端接口与光链路另行实测。

**评委操作**　运行 `python cases.py solder --csv generated/solder.csv` 核对载板引脚。运行 `python gm_sdk.py --reference sm3 616263` 得到 `abc` 的 SM3 摘要。运行 `python gm_sdk.py --reference ir_send 004952ff` 查看模拟红外加密收发。运行 `python cases.py secure-link` 检查篡改和重放。

**Agent Skill 附件**　`usb-ir-core-skill.zip` 包含 Skill、可运行脚本、工程和用例。从 Codex 调用 `$usb-ir-core` 可复现。模型验证采用 OpenAI `gpt-6.2-sol`，运行命令及输出随仓库发布。[下载附件](../downloads/usb-ir-core-skill.zip) · [评审用例与证据](agent-skill.md)

**视频标题**　N32S032 国密算法开发板、加密红外串口与 AI 接线检查

**视频简介**　演示 USB 与 UART 共用的开发接口、SM3 摘要、SM4-GCM 红外帧的模拟收发，以及如何用 AI 从嘉立创 EDA 工程出具接线表。片中终端文本取自真实命令输出。仓库提供工程、开发包、协议、案例和验收表。#嘉立创EDA AI生态热身赛

[公开仓库](https://github.com/wangkj123/usb-ir-core-agent) · [在线视频](https://wangkj123.github.io/usb-ir-core-agent/) · [官方活动](https://oshwhub.com/activities/ai-hardware-tool-ecosystem)
