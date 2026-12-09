"""
MIT License

Copyright (c) 2026 sidianneng

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import time
import config
from key import JoyKeys
from display import Display
from network import ApiClient
from sound import Sound

# Screen index -> (ApiClient method, Display setter)
ROUTES = (
    ('get_weather', 'set_weather'),
    ('get_price',   'set_price'),
    ('get_news',    'set_news'),
)

# Screen index -> (start_text, done_text)
SPEAK = (
    ('天气信息获取中', '天气获取完毕'),
    ('价格信息获取中', '价格获取完毕'),
    ('新闻信息获取中', '新闻获取完毕'),
)

def _speak_text_weather(data):
    w = data.get('data', {})
    addr  = w.get('address', '')
    temp  = w.get('temp', '')
    cond  = w.get('weather', '')
    wind  = w.get('windDirection', '')
    power = w.get('windPower', '')
    hum   = w.get('humidity', '')
    # windPower like "3-4" -> "3到4级"
    if '-' in str(power):
        lo, hi = str(power).split('-', 1)
        power_txt = '%s到%s级' % (lo, hi)
    else:
        power_txt = '%s级' % power
    return '%s，当前%s，温度%s，%s%s，湿度%s' % (
        addr, cond, temp, wind, power_txt, hum)

def _speak_text_price(data):
    p = data.get('data', {})
    return '当前%s油价，92号%s元，95号%s元，0号%s元' % (
        p.get('province', ''), p.get('t92', ''), p.get('t95', ''), p.get('t0', ''))

def _speak_text_news(data):
    items = data.get('data', [])
    if not items:
        return '暂无新闻'
    it = items[0]
    return '新闻：%s，来源%s' % (it.get('title', ''), it.get('source', ''))

SPEAK_TEXT = (
    _speak_text_weather,
    _speak_text_price,
    _speak_text_news,
)

def load_screen(api, disp, index, snd):
    """Clear cache -> show loading -> speak start -> fetch -> speak done -> show data."""
    index = index % len(ROUTES)
    disp.clear_data(index)
    disp.show(index)                          # draw "loading"

    start_text, done_text = SPEAK[index]
    snd.speak(start_text)                     # "xxx获取中"

    fetch_name, set_name = ROUTES[index]
    data = getattr(api, fetch_name)()          # blocking fetch

    if data is not None:
        getattr(disp, set_name)(data)
        disp.refresh()                         # draw data
        snd.speak(done_text)                   # "xxx获取完毕"
        snd.speak(SPEAK_TEXT[index](data))
    else:
        snd.speak('信息获取失败')              # optional failure notice

print(config.Version)
key_input = JoyKeys()
disp = Display()
api = ApiClient()
snd = Sound(speed=80, volume=50)

disp.clear()
disp.showstr(50, 40, 'Personal')
disp.showstr(40, 60, 'Information')
disp.showstr(50, 80, 'Terminal')
snd.speak("欢迎使用个人信息终端")
snd.speak("左右拨动按键即可获取")

while True:
    key_event = key_input.next_event()
    if key_event is not None:
        kind, keyevent = key_event
        if keyevent == JoyKeys.K_LEFT:
            print('left')
            load_screen(api, disp, disp.index + 1, snd)
        elif keyevent == JoyKeys.K_RIGHT:
            print('right')
            load_screen(api, disp, disp.index - 1, snd)
        elif keyevent == JoyKeys.K_CENTER:
            print('center')
            load_screen(api, disp, disp.index, snd)
    time.sleep(0.1)