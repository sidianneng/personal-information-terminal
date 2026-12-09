# sound.py
# Text-to-speech wrapper around quectel.Audio.
#
# Usage:
#     snd = Sound()
#     snd.speak("今天天气 25 度")
#     snd.stop()      # optional: interrupt current speech
#     snd.deinit()    # optional: release audio resources

from quectel import Audio


class Sound:
    """Play a string via TTS using the Quectel audio module."""

    def __init__(self, speed=None, volume=None):
        self._audio = Audio()
        if not self._audio.init(self._on_event):
            raise RuntimeError("Audio init failed")

        # Optional tuning; only applied when provided.
        if speed is not None:
            self._audio.tts_set_speed(speed)
        if volume is not None:
            self._audio.tts_set_volume(volume)

    # ---- internal event handler (kept minimal) ----
    def _on_event(self, evt):
        if evt == Audio.TTS_END:
            print("tts finished")
        elif evt == Audio.TTS_STOP:
            print("tts stopped")
        # Play/record events are ignored by this wrapper.

    # ---- public API ----
    def speak(self, text):
        """Speak the given string via TTS."""
        if not text:
            return
        try:
            self._audio.tts_play(str(text))
        except Exception as e:
            print("speak failed:", e)

    def stop(self):
        """Stop any ongoing TTS playback."""
        try:
            self._audio.tts_stop()
        except Exception as e:
            print("stop failed:", e)

    def set_volume(self, volume):
        try:
            self._audio.tts_set_volume(volume)
        except Exception as e:
            print("set_volume failed:", e)

    def set_speed(self, speed):
        try:
            self._audio.tts_set_speed(speed)
        except Exception as e:
            print("set_speed failed:", e)

    def deinit(self):
        """Release audio resources."""
        try:
            self._audio.deinit()
        except Exception:
            pass