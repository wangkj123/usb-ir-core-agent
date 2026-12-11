# 国密算法开发包

桌面程序可通过 USB CDC 虚拟串口调用板端功能。嵌入式应用可用 UART 调用相同协议。在红外通信模式下，发送端把应用字节封装为 SM4-GCM 记录，接收端校验认证标签和帧序号后才交付数据。

## Python 调用

```python
from gm_sdk import Client, reference_exchange

kit = Client(reference_exchange)
print(kit.sm3(b"abc").hex())
print(kit.ir_send(b"\x00IR\xff"))
```

实现板端协议后，把 `Client(reference_exchange)` 换为 `with serial_client(port, baudrate=115200) as kit:`。两种物理接口均可使用这个适配器，USB CDC 由系统枚举端口，UART 接 3.3 V 转串口或用户载板。UART 的 J2.8 是 TX，J2.9 是 RX，J3.15 接地。核对供电方式后再接线。完整接线见 [UART 清单](../evidence/uart.csv)。

## 线协议 v1

串口配置默认 115200、8N1。每条消息为一个 UTF-8 JSON 对象，以 LF 结尾。单帧最多 8192 字节。主机串行发起请求，回复携带相同的 `id`。负载使用连续十六进制字符，最多 2048 字节。超时或回复编号不匹配时，关闭并重新连接可复位主机端会话。

```json
{"v":1,"id":2,"op":"sm3","args":{"data_hex":"616263"}}
{"v":1,"id":2,"ok":true,"result":{"digest_hex":"66c7f0f462eeedd9d1f2d46bdc10e4e24167c4875cf2f7a2297da02b8f4ba8e0"}}
```

|操作|输入|输出|
|---|---|---|
|`info`|空对象|`kit` 为 `n32s032-usb-gm`，`protocol` 为 `1`，另有 `backend` 和 `commands`|
|`sm3`|`data_hex`|32 字节 `digest_hex`|
|`random`|`length`，整数 1–256|`data_hex`|
|`ir_send`|`data_hex`|参考端点返回 `path=simulated-ir`、`authenticated`、`record_bytes` 与 `received_hex`|

失败响应带 `ok:false` 和 `error`。参考后端使用系统随机数、SM3 和 SM4-GCM，红外命令在主机内完成发送、认证和接收。演示的 SM4-GCM 每次使用独立随机密钥。板间部署需要配对和会话密钥管理，并分别管理两个方向的密钥。

## 板端联调验收

1. 固件分别在 USB CDC 和 UART 提供 `info`、`sm3`、`random`。用同一 Python 接口实测两种连接，核对 SM3 固定向量并记录板端版本。
2. 连接两块板。发送端接收 USB 或 UART 请求并发出加密记录。接收端经自身 USB 或 UART 回读有效载荷，记录距离、速率、丢帧和重连。
3. 核对篡改与重放拒绝，验证断电重启后切换会话密钥。SM2 签名和验签留作之后的板端接口扩展。
