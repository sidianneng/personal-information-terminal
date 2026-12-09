# Personal Information Terminal

A multi-function information terminal built on **NUCLEO-F413ZH** + **MicroPython**.
Using a color LCD and a five-way joystick, it switches between **Weather / Gasoline Price / News**
screens, with **TTS voice announcements** and **key-triggered refresh**.

---

## Features

- 🖥️ **ST7735 color LCD** (160×128 landscape) with three switchable screens
- 🕹️ **Five-way joystick** (single ADC channel, resistor divider) — up/down/left/right + center
- 🌐 **Network API** (mxnzp.com) for real-time data:
  - Weather (current weather of Wuhan)
  - Gasoline price (Hubei: 92# / 95# / 0#)
  - News (first item of NetEase news list)
- 🔊 **TTS voice**: announces "fetching" on entry, "done" plus content after fetch
- 🔁 **Center-key refresh**: re-fetch and re-announce the current screen
- 🎬 **Boot splash**: centered "Personal Information Terminal" plus a welcome voice

---

## Hardware Requirements

| Part | Notes |
|------|-------|
| board | uniknect-Gen1-Pro + NUCLEO-F413ZH (STM32F413ZH) |
| Display | ST7735 SPI color LCD, 160×128, rotation 1 (landscape) |
| Joystick | LCD expansion board five-way switch (TM-4175-B-B), wired to A3 = PC1 |
| Audio | Quectel module (`quectel.Audio` with TTS support) |
| Storage | SD card (for record/local wav playback; not used by this terminal) |

**Display wiring**:
- SPI1, DC = F12, CS = D14

**Joystick wiring**:
- A3 = PC1 = ADC1_IN11, see `config.Key_pin`

---

## Project Layout

```
.
├── main.py          # Entry: boot splash, main loop, screen loading & announcements
├── config.py        # Config: API credentials, joystick pin, version
├── network.py       # Network layer: ApiClient (weather / price / news)
├── display.py       # Display layer: ST7735 three-screen rendering
├── key.py           # Input layer: JoyKeys five-way joystick events
└── sound.py         # Voice layer: Sound (quectel.Audio TTS wrapper)
```

---

## Quick Start

### 1. Get API credentials

Register at [mxnzp.com](https://www.mxnzp.com) and apply for `app_id` / `app_secret`,
then fill them into `config.py`:

```python
APP_ID     = 'your_app_id'
APP_SECRET = 'your_app_secret'
```

> ⚠️ Without valid credentials, all network requests fail and screens stay at `loading...`.

### 2. Upload files

Upload all `.py` files to the board's filesystem (e.g. with Thonny / rshell / ampy).

### 3. Run

The board executes `main.py` automatically on power-up. Or from REPL:

```python
import main
```

---

## Usage

| Action | Effect |
|--------|--------|
| Power on | Shows "Personal Information Terminal" and speaks a welcome message |
| Tilt left / right | Switch to previous / next screen, auto-fetch and announce |
| Press center (CENTER) | Re-fetch and re-announce the current screen |

**Screen content**:

- **Weather**: title `Weather`, shows `Get weather Done` on success
- **Price**: title `Gasoline Prices`, shows 92#/95#/0# prices
- **News**: title `News`, shows `Get news Done` and the first news item's time

> The LCD uses a 16px ASCII-only font, so **Chinese renders as `?`** on screen;
> Chinese content is delivered via **TTS voice** instead.

---

## Architecture

```
main.py
  ├── key.JoyKeys       read joystick -> ('tap', key) events
  ├── display.Display   three-screen rendering + cache + clear_data/show/refresh
  ├── network.ApiClient three GETs -> dict or None
  └── sound.Sound       TTS wrapper: speak/stop/set_volume/set_speed
```

**`load_screen(api, disp, index, snd)`** is the core orchestration function:

```
1. disp.clear_data(index)          reset target screen cache
2. disp.show(index)                draw loading
3. snd.speak("fetching ...")
4. api.get_xxx()                   blocking fetch
5. disp.set_xxx(data) + refresh    draw data
6. snd.speak("done" + content)
```

On failure (`data is None`) it speaks "fetch failed" and the screen stays at loading.

---

## Module Reference

### `config.py`
- `Version`: version string
- `APP_ID` / `APP_SECRET`: mxnzp credentials (**required**)
- `Key_pin`: joystick ADC pin (default `'C1'` = A3)

### `network.py` — `ApiClient`
| Method | Description |
|--------|-------------|
| `get_weather()` | Current weather of Wuhan |
| `get_price()` | Gasoline prices of Hubei |
| `get_news()` | NetEase news list (typeId=532) |

Returns a `dict` on success, `None` on failure. Default timeout 10s; use `ApiClient(timeout=5)` to shorten.

### `display.py` — `Display`
| Method | Description |
|--------|-------------|
| `show(index)` | Switch to screen `index` and refresh |
| `refresh()` | Clear and redraw the current screen |
| `clear_data(index)` | Clear cached data of a screen (called before switching so it shows loading) |
| `set_weather/price/news(data)` | Store data |
| `showstr(x, y, text)` | Draw a string at a position (boot splash) |
| `clear()` | Clear the panel |

### `key.py` — `JoyKeys`
Single-ADC divider to detect five directions. `next_event()` returns `('tap', key)` or `None`.
Key constants: `K_LEFT / K_RIGHT / K_UP / K_DOWN / K_CENTER`.

> **Direction calibration**: the direction names in `_LEVELS` are calibrated on the real board.
> If directions are swapped, adjust that table.

### `sound.py` — `Sound`
TTS wrapper over `quectel.Audio`.
`speak(text)` / `stop()` / `set_volume()` / `set_speed()` / `deinit()`.

---

## Known Limitations

1. **Chinese on screen**: ST7735 16px font is ASCII-only; Chinese shows as `?`. Chinese is delivered via TTS.
2. **Async TTS**: `speak()` is non-blocking; consecutive calls may interrupt each other, so "done" and "content" in `load_screen` may overlap.
3. **Blocking network**: `api.get_xxx()` is blocking; slow networks stall the screen at loading.
4. **Hardcoded credentials**: `app_secret` is stored in plain text in `config.py`, intended for personal/learning use only.
5. **Script-style entry**: `main.py` runs at top level without a `main()` function / `__main__` guard.

---

## Troubleshooting

| Symptom | Check |
|---------|-------|
| Screen stays at `loading...` | Verify credentials in `config.py`; check `### GET` logs on serial |
| Chinese shows as `?` | Expected due to font limit; listen to TTS instead |
| Left/right directions swapped | Adjust the `_LEVELS` mapping in `key.py` |
| No TTS audio | Check Quectel init and `Sound(volume=...)` |
| `AttributeError: 'str' object has no attribute 'get'` | API returned non-dict; check `network.py` returns `resp.json()` |

---

## License

MIT License — see the header of `main.py`.
