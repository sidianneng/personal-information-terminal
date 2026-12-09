"""
 Five-way navigation key acquisition module

 Hardware: a five-way navigation switch whose five directions share one analog
   signal line. Each direction is connected in series with a different resistor,
   all converging to a common node. The common node is pulled up to 3V3 through
   a resistor and then fed into an MCU ADC channel. Pressing different directions
   changes the voltage divider ratio, so the ADC reading differs accordingly,
   allowing a single channel to distinguish the five keys.

   Wiring: Arduino A3 -> STM32 PC1 -> ADC1_IN11 (NUCLEO-F413ZH)
   This module opens that channel via Pin('C1').
"""

import config
from machine import ADC, Pin

_ADC_PIN = config.Key_pin


class JoyKeys:
    """Event source for five-way navigation keys."""

    # Logical key identifiers, exposed as class attributes
    K_LEFT, K_RIGHT, K_UP, K_DOWN, K_CENTER = 'L', 'R', 'U', 'D', 'C'

    def __init__(self, pin=_ADC_PIN):
        self._ch = ADC(Pin(pin))
        self._LEVELS = (
            (500,  self.K_LEFT),
            (1100, self.K_DOWN),
            (1800, self.K_CENTER),
            (2800, self.K_RIGHT),
            (3800, self.K_UP),
        )
        self._held_key = None

    def sample(self):
        return self._ch.read_u16() >> 4

    def current_key(self):
        v = self.sample()
        for bound, key in self._LEVELS:
            if v <= bound:
                return key
        return None

    def next_event(self):
        key = self.current_key()
        if key is None:
            self._held_key = None
            return None
        if self._held_key != key:
            self._held_key = key
            return ('tap', key)
        return None