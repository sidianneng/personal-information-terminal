# display.py
# Multi-screen LCD display controller.
#
# Each screen has its own layout and drawing routine. The controller only
# handles: hardware init, switching between screens, and clearing/refreshing.
# Layout details live inside each screen's draw method.
#
# LCD: ST7735 on SPI1 (DC=F12, CS=D14), rotation 1.
# Panel: 160x128 (landscape). Only one font size (16) is available.

import machine
from st7735 import LCD

# ---- RGB565 colours ----
BLACK  = 0x0000
WHITE  = 0xFFFF
CYAN   = 0x07FF
YELLOW = 0xFFE0
GREEN  = 0x07E0
RED    = 0xF800

# ---- Panel geometry (rotation 1, landscape) ----
WIDTH  = 160
HEIGHT = 128

# ---- Single available font size ----
FONT_SIZE = 16

def _safe(text, width):
    """Keep printable ASCII only; replace others with '?', truncate to width."""
    s = ''.join(c if 32 <= ord(c) < 127 else '?' for c in str(text))
    return s[:width]

class Display:
    """Multi-screen display controller.

    Usage:
        d = Display()
        d.show(0)           # draw screen 0
        d.next() / d.prev() # cycle
        d.refresh()         # redraw current screen (e.g. after data update)
    """

    def __init__(self):
        spi = machine.SPI(1, baudrate=10000000, polarity=0, phase=0)
        self._lcd = LCD(spi, dc_pin='F12', cs_pin='D14')
        self._lcd.set_rotation(1)
        self._lcd.fill_screen(BLACK)
        self._lcd.flush()

        self._index = 0
        # Cached data per screen; None means "not fetched yet".
        self._weather = None
        self._price = None
        self._news = None

        # Screen dispatch table: index -> bound draw method.
        # Add a screen = add one entry + one method. Controller stays untouched.
        self._drawers = (
            self._draw_weather,
            self._draw_price,
            self._draw_news,
        )

    # ---- Data setters (called by the app after API fetch) ----
    def set_weather(self, data):
        self._weather = data

    def set_price(self, data):
        self._price = data

    def set_news(self, data):
        self._news = data
    

    # ---- Low-level drawing helpers (shared) ----
    def _text(self, x, y, text, fg=WHITE, bg=BLACK):
        try:
            self._lcd.show_string(x, y, text, fg, bg, FONT_SIZE)
        except Exception as e:
            print('### text error at (%d,%d): %s' % (x, y, e))

    @staticmethod
    def _text_width(text):
        # Approximate width for the ST7735 base 6x8 font scaled to FONT_SIZE.
        return len(text) * (6 * FONT_SIZE // 8)

    def _centered(self, text, fg=WHITE, bg=BLACK):
        """Draw one line horizontally centered, vertically centered on panel."""
        w = self._text_width(text)
        x = max(0, (WIDTH - w) // 2)
        y = max(0, (HEIGHT - FONT_SIZE) // 2)
        self._text(x, y, text, fg, bg)

    # ---- Screen: weather ----
    def _draw_weather(self):
        d = self._weather
        self._text(50, 4, 'Weather', CYAN)
        if d is None:
            self._text(0, 28, 'loading...', WHITE)
            return
        w = d.get('data', {})
        self._text(0, 28, 'Get weather Done', WHITE)

    # ---- Screen: price ----
    def _draw_price(self):
        d = self._price
        self._text(20, 4, 'Gasoline Prices', YELLOW)
        if d is None:
            self._text(0, 28, 'loading...', WHITE)
            return
        p = d.get('data', {})
        self._text(40, 28, '92#: %s' % p.get('t92', '?'), YELLOW)
        self._text(40, 48, '95#: %s' % p.get('t95', '?'), YELLOW)
        self._text(40, 68, '0# : %s' % p.get('t0', '?'), YELLOW)

    # ---- Screen: news ----
    def _draw_news(self):
        d = self._news
        self._text(60, 4, 'News', GREEN)
        if d is None:
            self._text(0, 28, 'loading...', WHITE)
            return
        # news 'data' is a LIST; show only the first item.
        items = d.get('data', [])
        if not items:
            self._text(0, 28, 'no news', WHITE)
            return
        it = items[0]
        post = str(it.get('postTime', ''))
        self._text(0, 28, 'Get news Done', WHITE)
        self._text(0, 48, _safe(post, 19), YELLOW)

    # ---- Public API ----
    @property
    def index(self):
        return self._index
    
    def clear_data(self, index):
        """Reset cached data for a given screen index."""
        if index == 0:
            self._weather = None
        elif index == 1:
            self._price = None
        elif index == 2:
            self._news = None

    def show(self, index):
        n = len(self._drawers)
        self._index = index % n
        self.refresh()

    def next(self):
        self.show(self._index + 1)

    def prev(self):
        self.show(self._index - 1)

    def refresh(self):
        """Clear the panel and redraw the current screen."""
        self._lcd.fill_screen(BLACK)
        self._drawers[self._index]()
        self._lcd.flush()
    def showstr(self, x, y, text, fg=WHITE):
        self._text(x, y, text, fg)
        self._lcd.flush()
    def clear(self):
        """Public: fill the panel with black and flush."""
        self._lcd.fill_screen(BLACK)
        self._lcd.flush()