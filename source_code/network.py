# api_client.py
# Network API client for weather / price / news.
#
# Each public method performs one GET, checks the status code, parses JSON and
# returns the payload as a Python dict. On any failure it returns None so the
# caller can keep rendering instead of crashing.

import config
import urequests

# Shared credentials for the mxnzp API
_APP_ID = config.APP_ID
_APP_SECRET = config.APP_SECRET


class ApiClient:
    """Thin wrapper around urequests for three data sources.

    Usage:
        api = ApiClient()
        weather = api.get_weather()   # dict or None
        price   = api.get_price()     # dict or None
        news    = api.get_news()      # dict or None
    """

    # Base URL + fixed query tails per endpoint.
    _URL_WEATHER = (
        'https://www.mxnzp.com/api/weather/current/%E6%AD%A6%E6%B1%89%E5%B8%82'
        '?app_id={id}&app_secret={secret}'
    )
    _URL_PRICE = (
        'https://www.mxnzp.com/api/oil/search?province=%E6%B9%96%E5%8C%97'
        '&app_id={id}&app_secret={secret}'
    )
    _URL_NEWS = (
        'https://www.mxnzp.com/api/news/list/v2?typeId=532&page=1'
        '&app_id={id}&app_secret={secret}'
    )

    def __init__(self, timeout=10):
        self._timeout = timeout

    # ---- internal helper ----
    def _get_json(self, url, label):
        """GET url, return parsed JSON dict, or None on failure."""
        print('### GET [%s] %s' % (label, url))
        try:
            resp = urequests.get(url, timeout=self._timeout)
        except Exception as e:
            print('*** [%s] request exception: %s' % (label, e))
            return None

        try:
            code = resp.status_code
            if code != 200:
                print('*** [%s] HTTP %d' % (label, code))
                return None
            try:
                data = resp.json()
                #data = resp.text
            except Exception as e:
                print('*** [%s] JSON parse error: %s' % (label, e))
                return None
            print('### [%s] OK' % label)
            return data
        finally:
            # Always close, even if parsing raised.
            try:
                resp.close()
            except Exception:
                pass

    def _build(self, template):
        return template.format(id=_APP_ID, secret=_APP_SECRET)

    # ---- public endpoints ----
    def get_weather(self):
        """Return weather JSON dict (mxnzp weather/current), or None."""
        return self._get_json(self._build(self._URL_WEATHER), 'weather')

    def get_price(self):
        """Return oil price JSON dict (mxnzp oil/search), or None."""
        return self._get_json(self._build(self._URL_PRICE), 'price')

    def get_news(self):
        """Return news list JSON dict (mxnzp news/list/v2), or None."""
        return self._get_json(self._build(self._URL_NEWS), 'news')