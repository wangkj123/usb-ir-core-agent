# 立项与视频发布资料

项目名称为 **USB 红外加密串口多合一核心板设计助手**。选择 AI Agent 赛道（Skill），模型厂商和版本填写 OpenAI GPT-6，运行宿主为 Codex。

**一句话介绍**　让 AI 直接读嘉立创 EDA 工程，根据 USB、杜邦线、排针或焊装需求出具可复核的核心板接线表。

**项目目标简述**　硬件开发人员在调试桌上使用 USB，做载板时则要保留供电、共地和串口信号。一次看反引脚或使用过期图纸，就可能做错载板。本工具从 N32S032 核心板的四页原理图与 PCB 核对红外电阻及接口网络，输出装配接线表。当图纸变化或焊盘网络不一致时，定位差异并停止出表。配套加密帧案例用于在主机上验证后续红外无线串口的协议设计。

**评委操作**　运行 `python cases.py solder --csv generated/solder.csv`，与 PCB 上 J2.8、J2.9、J3.14、J3.15 交叉核对。运行 `python cases.py changed-sheet` 观察设计变化，再运行 `python cases.py secure-link` 检查受损数据和重放帧。

**视频标题**　从 USB 调试到载板焊装：让 AI 从嘉立创 EDA 工程生成接线表

**视频简介**　同一块 USB 红外核心板，换成杜邦线或焊到载板时，如何找到真实引脚？演示使用真实 PCB 与原理图，现场运行接线、图纸变化和加密环回案例。片中终端文本取自命令的实际输出，铜线图由工程数据绘制。仓库提供工程、脚本、案例及状态表。#嘉立创EDA AI生态热身赛

[项目主页](https://github.com/wangkj123/usb-ir-core-agent) · [演示视频](../media/demo.mp4) · [官方活动](https://oshwhub.com/activities/ai-hardware-tool-ecosystem)
