"""
Конфигурация торговых активов и источников данных
Торговый бот v5.1 — индекс МосБиржи, без сбербанка/imoexf
"""

import os

# ============================================================================
# ОСНОВНЫЕ АКТИВЫ
# ============================================================================
TOPICS = {
    'нефть': 'Brent Crude Oil',
    'золото': 'Gold (XAU/USD)',
    'рубль-доллар': 'USD/RUB',
    'usdt': 'Tether (USDT/RUB)',
    'usdc': 'USD Coin (USDC/RUB)',
    'bitcoin': 'Bitcoin (BTC/USD)',
    'ethereum': 'Ethereum (ETH/USD)',
    'imoex': 'Индекс МосБиржи',
}

# ============================================================================
# ИСТОЧНИКИ ЦЕН
# ============================================================================
YAHOO_TICKERS = {
    'нефть': 'BZ=F',
    'золото': 'GC=F',
    'рубль-доллар': 'USDRUB=X',
    'usdt': 'USDT-USD',
    'usdc': 'USDC-USD',
    'bitcoin': 'BTC-USD',
    'ethereum': 'ETH-USD',
    'imoex': 'IMOEX.ME',
}

COINGECKO_IDS = {
    'usdt': 'tether',
    'usdc': 'usd-coin',
    'bitcoin': 'bitcoin',
    'ethereum': 'ethereum',
    'sbgd': os.getenv('CUSTOM_TOKEN_1_COINGECKO_ID', 'sbgd'),
}

FALLBACK_TICKERS = {
    'нефть': 'CL=F',
    'imoex': 'IMOEX.ME',
}

FALLBACK_PRICES = {
    'нефть': 70.0,
    'золото': 2350.0,
    'рубль-доллар': 92.0,
    'usdt': 1.0,
    'usdc': 1.0,
    'bitcoin': 95000.0,
    'ethereum': 3200.0,
    'imoex': 3000.0,
}

# ============================================================================
# ФОНДОВЫЕ ИНДЕКСЫ
# ============================================================================
STOCK_INDICES = {
    'sp500': '^GSPC',
    'nasdaq': '^IXIC',
    'dow': '^DJI',
    'vix': '^VIX',
    'moex': '^MOEX',
    'dax': '^GDAXI',
    'ftse': '^FTSE',
    'nikkei': '^N225',
}

INDEX_NAMES = {
    'sp500': 'S&P 500',
    'nasdaq': 'NASDAQ',
    'dow': 'Dow Jones',
    'vix': 'VIX (страх)',
    'moex': 'МосБиржа',
    'dax': 'DAX (Германия)',
    'ftse': 'FTSE 100 (UK)',
    'nikkei': 'Nikkei (Япония)',
}

# ============================================================================
# ВАЛЮТЫ ОТОБРАЖЕНИЯ
# ============================================================================
CURRENCY_MAP = {
    'usdt': '₽',
    'usdc': '₽',
    'imoex': '₽',
    'рубль-доллар': '₽',
}
DEFAULT_CURRENCY = '$'

NEEDS_USD_TO_RUB = ['usdt', 'usdc']

# ============================================================================
# ПАРАМЕТРЫ ТОРГОВЛИ
# ============================================================================
TRADING_PARAMS = {
    'bitcoin': {'stop_mult': 2.0, 'profit_mult': 4.0, 'signal_validity': '24-48 часов'},
    'ethereum': {'stop_mult': 2.0, 'profit_mult': 4.0, 'signal_validity': '24-48 часов'},
    'sbgd': {'stop_mult': 2.5, 'profit_mult': 5.0, 'signal_validity': '24-48 часов'},
    'usdt': {'stop_mult': 1.0, 'profit_mult': 2.0, 'signal_validity': '1-3 дня'},
    'usdc': {'stop_mult': 1.0, 'profit_mult': 2.0, 'signal_validity': '1-3 дня'},
    'imoex': {'stop_mult': 1.5, 'profit_mult': 3.0, 'signal_validity': '3-5 дней'},
}

DEFAULT_TRADING_PARAMS = {
    'stop_mult': 1.5,
    'profit_mult': 3.0,
    'signal_validity': '3-5 дней',
}

# ============================================================================
# ИСТОЧНИКИ НОВОСТЕЙ (RSS)
# ============================================================================
RSS_FEEDS = {
    'нефть': [
        'https://news.google.com/rss/search?q=oil+price+crude+OR+brent&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=нефть+цена&hl=ru&gl=RU&ceid=RU:ru',
    ],
    'золото': [
        'https://news.google.com/rss/search?q=gold+price+OR+xauusd&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=золото+цена&hl=ru&gl=RU&ceid=RU:ru',
    ],
    'рубль-доллар': [
        'https://news.google.com/rss/search?q=ruble+dollar+OR+usdrub&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=рубль+доллар+курс&hl=ru&gl=RU&ceid=RU:ru',
    ],
    'usdt': [
        'https://news.google.com/rss/search?q=tether+OR+usdt+crypto&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=usdt+тезер+крипто&hl=ru&gl=RU&ceid=RU:ru',
    ],
    'usdc': [
        'https://news.google.com/rss/search?q=usdc+circle+stablecoin&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=usdc+стейблкоин&hl=ru&gl=RU&ceid=RU:ru',
    ],
    'bitcoin': [
        'https://news.google.com/rss/search?q=bitcoin+price+OR+btc&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=биткоин+цена&hl=ru&gl=RU&ceid=RU:ru',
    ],
    'ethereum': [
        'https://news.google.com/rss/search?q=ethereum+price+OR+eth&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=эфириум+цена&hl=ru&gl=RU&ceid=RU:ru',
    ],
    'imoex': [
        'https://news.google.com/rss/search?q=moscow+exchange+index+IMOEX&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=индекс+мосбиржи&hl=ru&gl=RU&ceid=RU:ru',
        'https://news.google.com/rss/search?q=mosbirzha+stock+market&hl=en-US&gl=US&ceid=US:en',
    ],
    'stock_market': [
        'https://news.google.com/rss/search?q=stock+market+OR+sp500+OR+nasdaq&hl=en-US&gl=US&ceid=US:en',
        'https://news.google.com/rss/search?q=фондовый+рынок+акции&hl=ru&gl=RU&ceid=RU:ru',
        'https://news.google.com/rss/search?q=fed+rate+OR+interest+rates&hl=en-US&gl=US&ceid=US:en',
    ],
}

# ============================================================================
# КЛЮЧЕВЫЕ СЛОВА ДЛЯ СЕНТИМЕНТ-АНАЛИЗА
# ============================================================================
KEYWORDS = {
    'нефть': {
        'positive': ['рост', 'дефицит', 'спрос', 'ОПЕК', 'bullish', 'gain', 'rise', 'surge', 'rally'],
        'negative': ['падение', 'избыток', 'рецессия', 'bearish', 'decline', 'fall', 'plunge']
    },
    'золото': {
        'positive': ['рост', 'убежище', 'инфляция', 'safe haven', 'rally', 'record'],
        'negative': ['падение', 'сильный доллар', 'decline', 'strong dollar']
    },
    'рубль-доллар': {
        'positive': ['укрепление рубля', 'рост рубля', 'strengthen'],
        'negative': ['ослабление', 'падение рубля', 'санкции', 'weakness']
    },
    'usdt': {
        'positive': ['принятие', 'объём', 'ликвидность', 'стабильность', 'аудит', 'резервы',
                     'adoption', 'volume', 'liquidity', 'stable', 'audit', 'reserves'],
        'negative': ['depeg', 'отвязка', 'санкции', 'блокировка', 'проблемы',
                     'regulation', 'ban', 'hack', 'concerns', 'risk', 'investigation']
    },
    'usdc': {
        'positive': ['Circle', 'регуляция', 'прозрачность', 'аудит', 'банки', 'принятие',
                     'transparency', 'audit', 'banks', 'adoption', 'compliant'],
        'negative': ['depeg', 'отвязка', 'проблемы', 'банкротство',
                     'concerns', 'risk', 'reserve', 'crisis', 'delisting']
    },
    'bitcoin': {
        'positive': ['рост', 'ралли', 'ETF', 'принятие', 'институционал', 'halving', 'майнинг',
                     'bullish', 'rally', 'adoption', 'institutional', 'ETF', 'buy',
                     'surge', 'record', 'halving', 'breakout', 'accumulate'],
        'negative': ['падение', 'взлом', 'запрет', 'regulation', 'SEC', 'crash', 'dump',
                     'ban', 'hack', 'liquidation', 'sell-off', 'correction', 'fear', 'weak']
    },
    'ethereum': {
        'positive': ['рост', 'обновление', 'DeFi', 'стейкинг', 'принятие', 'ETF',
                     'bullish', 'rally', 'upgrade', 'defi', 'staking', 'adoption', 'buy'],
        'negative': ['падение', 'взлом', 'проблемы', 'regulation', 'crash', 'dump',
                     'hack', 'concerns', 'sell-off', 'correction', 'weak']
    },
    'imoex': {
        'positive': ['рост', 'бычий рынок', 'рекорд', 'прибыль', 'рост рынка', 'покупки',
                     'bull market', 'rally', 'record high', 'earnings', 'upgrade', 'growth'],
        'negative': ['падение', 'медвежий рынок', 'кризис', 'рецессия', 'санкции', 'распродажа',
                     'bear market', 'crash', 'recession', 'sell-off', 'correction', 'downgrade']
    },
    'stock_market': {
        'positive': ['рост рынка', 'бычий рынок', 'рекорд', 'прибыль', 'смягчение', 'снижение ставок',
                     'bull market', 'rally', 'record high', 'earnings', 'rate cut',
                     'dovish', 'growth', 'recovery', 'beat expectations', 'upgrade'],
        'negative': ['падение рынка', 'медвежий рынок', 'кризис', 'рецессия', 'повышение ставок', 'инфляция',
                     'bear market', 'crash', 'recession', 'rate hike', 'inflation',
                     'hawkish', 'slowdown', 'correction', 'sell-off', 'missed']
    },
}

# ============================================================================
# КАТЕГОРИИ ДЛЯ АНАЛИЗА МНЕНИЙ
# ============================================================================
TOPIC_CATEGORIES = {
    'нефть': 'сырьё',
    'золото': 'сырьё',
    'рубль-доллар': 'россия',
    'usdt': 'крипта',
    'usdc': 'крипта',
    'bitcoin': 'крипта',
    'ethereum': 'крипта',
    'imoex': 'россия',
    'stock_market': 'общий_рынок',
}

TOPIC_KEYWORDS = {
    'bitcoin': ['bitcoin', 'btc', 'биткоин', 'биток'],
    'ethereum': ['ethereum', 'eth', 'эфир', 'эфириум'],
    'золото': ['gold', 'золото', 'xau'],
    'нефть': ['oil', 'нефть', 'brent', 'брент', 'wti'],
    'рубль-доллар': ['ruble', 'рубль', 'usd/rub', 'доллар'],
    'usdt': ['usdt', 'tether', 'тезер'],
    'usdc': ['usdc', 'circle'],
    'imoex': ['imoex', 'мосбиржа', 'индекс мосбиржи', 'moscow exchange', 'mosbirzha'],
}
