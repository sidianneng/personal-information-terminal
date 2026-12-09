# 个人信息终端 | [Personal Information Terminal](./README-EN.md)

基于 **NUCLEO-F413ZH** + **MicroPython** 的多功能信息终端。通过 LCD 彩屏与五向摇杆，
在 **天气 / 油价 / 新闻** 三个页面间切换，支持 **TTS 语音播报** 与 **按键重刷**。

---

## 功能特性

- 🖥️ **ST7735 彩屏**（160×128 横屏）三界面切换显示
- 🕹️ **五向摇杆**（单 ADC 通道分压识别）上下左右+中键
- 🌐 **网络 API**（mxnzp.com）拉取实时数据：
  - 天气（武汉市当前天气）
  - 油价（湖北省 92#/95#/0#）
  - 新闻（网易新闻列表第一条）
- 🔊 **TTS 语音播报**：进入页面播报"获取中"，完成后播报"获取完毕"及内容
- 🔁 **中键重刷**：按下 CENTER 重新获取并播报当前页
- 🎬 **开机画面**：居中显示 "Personal Information Terminal" 并播报欢迎语

---

## 硬件要求

| 部件 | 说明 |
|------|------|
| 开发板 | uniknect-Gen1-Pro + NUCLEO-F413ZH（STM32F413ZH） |
| 显示屏 | ST7735 SPI 彩屏，160×128，旋转 1（横屏） |
| 摇杆 | LCD 拓展板五向摇杆（TM-4175-B-B），接 A3 = PC1 |
| 音频 | Quectel 模组（`quectel.Audio` TTS 支持） |
| 存储 | SD 卡（录音/播放本地 wav 用，本终端未启用） |

**接线**（屏）：
- SPI1，DC = F12，CS = D14

**接线**（摇杆）：
- A3 = PC1 = ADC1_IN11，见 `config.Key_pin`

---

## 目录结构

```
.
├── main.py          # 主程序：开机画面、主循环、页面加载与播报编排
├── config.py        # 配置：API 凭证、摇杆引脚、版本号
├── network.py       # 网络层：ApiClient（weather / price / news）
├── display.py       # 显示层：ST7735 三界面渲染
├── key.py           # 输入层：JoyKeys 五向摇杆事件
└── sound.py         # 语音层：Sound（quectel.Audio TTS 封装）
```

---

## 快速开始

### 1. 获取 API 凭证

到 [mxnzp.com](https://www.mxnzp.com) 注册并申请 `app_id` / `app_secret`，
填入 `config.py`：

```python
APP_ID     = '你的 app_id'
APP_SECRET = '你的 app_secret'
```

> ⚠️ 未填入真实凭证时，所有网络请求都会失败，页面将停留在 `loading...`。

### 2. 上传文件

将全部 `.py` 文件上传到开发板文件系统（如用 Thonny / rshell / ampy）。

### 3. 运行

开发板上电后自动执行 `main.py`。或 REPL 中：

```python
import main
```

---

## 使用说明

| 操作 | 效果 |
|------|------|
| 开机 | 屏显 "Personal Information Terminal"，播报欢迎语 |
| 左 / 右拨动 | 切换到上一屏 / 下一屏，自动拉取并播报该页数据 |
| 按下中键（CENTER） | 重新获取并播报当前页 |

**页面内容**：

- **Weather**：标题 `Weather`，成功后显示 `Get weather Done`
- **Price**：标题 `Gasoline Prices`，显示 92#/95#/0# 油价
- **News**：标题 `News`，成功后显示 `Get news Done` 与首条新闻时间

> 屏字体为 16 号 ASCII 字体，**中文在屏上显示为 `?`**；中文内容通过 **TTS 语音** 播报。

---

## 架构说明

```
main.py
  ├── key.JoyKeys       读摇杆 -> ('tap', key) 事件
  ├── display.Display   三界面渲染 + 缓存 + clear_data/show/refresh
  ├── network.ApiClient 三个 GET -> dict 或 None
  └── sound.Sound       TTS 封装 speak/stop/set_volume/set_speed
```

**`load_screen(api, disp, index, snd)`** 是核心编排函数：

```
1. disp.clear_data(index)      清目标屏缓存
2. disp.show(index)            画 loading
3. snd.speak("xxx获取中")
4. api.get_xxx()               阻塞拉数据
5. disp.set_xxx(data) + refresh 画数据
6. snd.speak("xxx获取完毕" + 内容)
```

失败（`data is None`）时播报"信息获取失败"，屏保持 loading。

---

## 各模块说明

### `config.py`
- `Version`：版本号
- `APP_ID` / `APP_SECRET`：mxnzp 凭证（**必填**）
- `Key_pin`：摇杆 ADC 引脚（默认 `'C1'` = A3）

### `network.py` — `ApiClient`
| 方法 | 说明 |
|------|------|
| `get_weather()` | 武汉市当前天气 |
| `get_price()` | 湖北省油价 |
| `get_news()` | 网易新闻列表（typeId=532） |

成功返回 `dict`，失败返回 `None`。超时默认 10 秒，可 `ApiClient(timeout=5)`。

### `display.py` — `Display`
| 方法 | 说明 |
|------|------|
| `show(index)` | 切到第 index 屏并刷新 |
| `refresh()` | 清屏重绘当前屏 |
| `clear_data(index)` | 清指定屏缓存（切屏前调，使界面回到 loading） |
| `set_weather/price/news(data)` | 存入数据 |
| `showstr(x, y, text)` | 在指定位置写字符串（开机画面用） |
| `clear()` | 清屏 |

### `key.py` — `JoyKeys`
单 ADC 分压识别五向。`next_event()` 返回 `('tap', key)` 或 `None`。
键位常量：`K_LEFT/K_RIGHT/K_UP/K_DOWN/K_CENTER`。

> **方向校准**：`_LEVELS` 里的方向名按实机标定。若方向错乱，调整该表即可。

### `sound.py` — `Sound`
`quectel.Audio` 的 TTS 封装。
`speak(text)` / `stop()` / `set_volume()` / `set_speed()` / `deinit()`。

---

## 已知限制

1. **中文显示**：ST7735 16 号字体仅 ASCII，中文在屏上显示为 `?`；中文靠 TTS 播报。
2. **TTS 异步**：`speak()` 非阻塞，连续多次调用可能互相打断；`load_screen` 中"获取完毕"与"内容"可能重叠。
3. **网络阻塞**：`api.get_xxx()` 为阻塞调用，网络慢时切屏会停顿在 loading。
4. **凭证硬编码**：`config.py` 中明文存放 app_secret，仅供个人/学习使用。
5. **主程序为脚本式入口**：`main.py` 顶层直接执行，未包 `main()` 函数。

---

## 故障排查

| 现象 | 排查 |
|------|------|
| 页面一直 `loading...` | 检查 `config.py` 凭证是否填入；串口看 `### GET` 日志 |
| 屏上中文显示 `?` | 正常，字体限制；听 TTS 播报 |
| 左右方向反了 | 调整 `key.py` 的 `_LEVELS` 方向映射 |
| TTS 无声音 | 检查 Quectel 模组初始化、音量 `Sound(volume=...)` |
| 报 `AttributeError 'str' object has no attribute 'get'` | API 返回非 dict，检查 `network.py` 是否返回 `resp.json()` |

---

## License

MIT License，见 `main.py` 头部。
