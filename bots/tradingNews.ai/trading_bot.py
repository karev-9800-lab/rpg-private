#!/bin/python3
"""
Торговый бот v4.8 — AI-powered с интерактивным ассистентом (финальный)
Исправления:
- Защита от двойного топика в NTFY URL
- Экспоненциальный откат при HTTP 429
- Защита от бесконечной петли подключений
- Обработка SSE heartbeat
Активы: нефть, золото, USD/RUB, Сбербанк, USDT, USDC, Bitcoin, Ethereum, SBGD + динамические
+ Фондовый рынок (S&P500, NASDAQ, DOW, VIX, МосБиржа, DAX, FTSE, Nikkei)
+ Мнения аналитиков и инвесторов (Reddit)
+ Интерактивный ИИ-ассистент через Ntfy
+ Индикаторы: RSI, Stochastic, EMA Cross, Bollinger, ATR
"""

import asyncio
import aiohttp
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv
import re
import requests
import json
import hashlib
import time
import pandas as pd
import feedparser
from aiohttp import ClientSession
from email.utils import parsedate_to_datetime

try:
    import psycopg2
    from psycopg2.extras import Json
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    Json = lambda x: json.dumps(x)

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# OLLAMA AI ANALYZER
# ============================================================================
class OllamaAnalyzer:
    """AI-аналитика через Ollama"""

    def __init__(self):
        self.url = os.getenv('OLLAMA_URL', 'http://localhost:11434')
        self.model = os.getenv('OLLAMA_MODEL', 'qwen2.5:3b')
        self.enabled = os.getenv('OLLAMA_ENABLED', 'false').lower() == 'true'
        self.timeout = int(os.getenv('OLLAMA_TIMEOUT', '90'))
        self.max_tokens = int(os.getenv('OLLAMA_MAX_TOKENS', '300'))
        self.use_for_signals = os.getenv('OLLAMA_USE_FOR_SIGNALS', 'true').lower() == 'true'
        self.use_for_news = os.getenv('OLLAMA_USE_FOR_NEWS', 'true').lower() == 'true'
        self.keep_alive = os.getenv('OLLAMA_KEEP_ALIVE', '30m')
        self.min_confidence_for_ai = int(os.getenv('OLLAMA_MIN_CONFIDENCE_FOR_AI', '50'))

        self.cache = {}
        self.stats = {'calls': 0, 'success': 0, 'failed': 0, 'total_time': 0, 'cache_hits': 0}

        if self.enabled:
            logger.info(f"🤖 Ollama: {self.url} / {self.model}")
            asyncio.create_task(self._preload_model())

    async def _preload_model(self):
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{self.url}/api/generate"
                payload = {
                    "model": self.model,
                    "prompt": "hello",
                    "keep_alive": self.keep_alive,
                    "stream": False,
                    "options": {"num_predict": 3}
                }
                timeout = aiohttp.ClientTimeout(total=30)
                async with session.post(url, json=payload, timeout=timeout) as resp:
                    if resp.status == 200:
                        logger.info(f"🤖 Модель {self.model} предзагружена")
        except Exception as e:
            logger.debug(f"Предзагрузка: {e}")

    async def _call_model(self, prompt: str, max_tokens: int = None) -> Optional[str]:
        if not self.enabled:
            return None

        if max_tokens is None:
            max_tokens = self.max_tokens

        cache_key = hashlib.md5(f"{self.model}:{prompt[:300]}".encode()).hexdigest()
        if cache_key in self.cache:
            self.stats['cache_hits'] += 1
            return self.cache[cache_key]

        url = f"{self.url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": self.keep_alive,
            "options": {
                "temperature": 0.2,
                "num_predict": max_tokens,
                "top_p": 0.9,
                "num_ctx": 2048,
                "stop": ["\n\n\n", "```", "---"]
            }
        }

        start_time = time.time()
        try:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(url, json=payload) as resp:
                    if resp.status != 200:
                        self.stats['failed'] += 1
                        return None

                    data = await resp.json()
                    response = data.get('response', '').strip()

                    elapsed = time.time() - start_time
                    self.stats['calls'] += 1
                    self.stats['success'] += 1
                    self.stats['total_time'] += elapsed

                    if len(self.cache) > 50:
                        keys = list(self.cache.keys())
                        for k in keys[:25]:
                            del self.cache[k]
                    self.cache[cache_key] = response

                    logger.info(f"🤖 Ответ за {elapsed:.1f}s ({len(response)} симв)")
                    return response

        except asyncio.TimeoutError:
            logger.warning(f"🤖 Ollama timeout ({self.timeout}s)")
            self.stats['failed'] += 1
            return None
        except Exception as e:
            logger.warning(f"🤖 Ошибка: {e}")
            self.stats['failed'] += 1
            return None

    async def analyze_news_context(self, topic: str, news_list: List[Dict],
                                    price: float = None) -> Dict:
        if not self.enabled or not self.use_for_news or not news_list:
            return self._empty_ai_result()

        news_text = "\n".join([
            f"- {n['title'][:80]}"
            for n in news_list[:8]
        ])

        price_str = f" Текущая цена ${price:.4f}." if price else ""

        prompt = f"""Ты финансовый аналитик. Проанализируй новости про {topic}.{price_str}

НОВОСТИ:
{news_text}

Ответь СТРОГО в этом формате:

SUMMARY: одно предложение о ситуации
DRIVERS: фактор 1; фактор 2; фактор 3
RISKS: риск 1; риск 2
SENTIMENT: bullish или bearish или neutral
CONFIDENCE: число от 0 до 100

Не добавляй пояснений. Только эти 5 строк."""

        response = await self._call_model(prompt, max_tokens=250)
        return self._parse_text_response(response)

    def _parse_text_response(self, response: Optional[str]) -> Dict:
        empty = self._empty_ai_result()
        if not response:
            return empty

        text = response.strip()
        text = re.sub(r'```[a-z]*\n?', '', text)
        text = re.sub(r'```', '', text)

        result = {
            'ai_summary': '',
            'key_drivers': [],
            'risk_factors': [],
            'sentiment_ai': 'neutral',
            'confidence_ai': 50,
            'ai_available': True
        }

        lines = [l.strip() for l in text.split('\n') if l.strip()]

        for line in lines:
            line_upper = line.upper()

            if line_upper.startswith('SUMMARY:') or line_upper.startswith('РЕЗЮМЕ:'):
                result['ai_summary'] = line.split(':', 1)[1].strip()[:300]
            elif line_upper.startswith('DRIVERS:') or line_upper.startswith('ФАКТОРЫ:') or line_upper.startswith('ДРАЙВЕРЫ:'):
                drivers_text = line.split(':', 1)[1].strip()
                drivers = [d.strip() for d in drivers_text.split(';') if d.strip()]
                result['key_drivers'] = [d[:100] for d in drivers[:3]]
            elif line_upper.startswith('RISKS:') or line_upper.startswith('РИСКИ:'):
                risks_text = line.split(':', 1)[1].strip()
                risks = [r.strip() for r in risks_text.split(';') if r.strip()]
                result['risk_factors'] = [r[:100] for r in risks[:2]]
            elif line_upper.startswith('SENTIMENT:') or line_upper.startswith('СЕНТИМЕНТ:') or line_upper.startswith('НАСТРОЕНИЕ:'):
                sent = line.split(':', 1)[1].strip().lower()
                if 'bull' in sent or 'позитив' in sent or 'рост' in sent or 'buy' in sent:
                    result['sentiment_ai'] = 'bullish'
                elif 'bear' in sent or 'негатив' in sent or 'падение' in sent or 'sell' in sent:
                    result['sentiment_ai'] = 'bearish'
                else:
                    result['sentiment_ai'] = 'neutral'
            elif line_upper.startswith('CONFIDENCE:') or line_upper.startswith('УВЕРЕННОСТЬ:'):
                conf_text = line.split(':', 1)[1].strip()
                match = re.search(r'(\d+)', conf_text)
                if match:
                    conf = int(match.group(1))
                    result['confidence_ai'] = min(max(conf, 0), 100)

        if not result['ai_summary'] and lines:
            result['ai_summary'] = lines[0][:300]

        if result['sentiment_ai'] == 'neutral' and result['ai_summary']:
            summary_lower = result['ai_summary'].lower()
            if any(w in summary_lower for w in ['рост', 'bullish', 'gain', 'rise', 'rally', 'повышение', 'сильный']):
                result['sentiment_ai'] = 'bullish'
            elif any(w in summary_lower for w in ['падение', 'bearish', 'decline', 'fall', 'слабый', 'снижение']):
                result['sentiment_ai'] = 'bearish'

        return result

    async def explain_signal(self, topic: str, signal: Dict,
                              ai_news_data: Dict = None) -> str:
        if not self.enabled or not self.use_for_signals:
            return signal.get('reasoning', '')

        if signal['confidence'] < self.min_confidence_for_ai:
            return signal.get('reasoning', '')

        tech = signal.get('technical', {})

        prompt = f"""Ты трейдер. Объясни сигнал {signal['action']} по {topic.upper()} за 2-3 предложения.

Данные:
- Цена: ${signal['price']:.4f}
- RSI: {tech.get('rsi', 0):.0f}
- Stochastic %K: {tech.get('stochastic_k', 50):.0f}
- EMA Cross: {tech.get('ema_cross', 'none')}
- Тренд: {tech.get('trend', '?')}

Напиши 2-3 коротких предложения: почему сигнал обоснован и на что смотреть."""

        response = await self._call_model(prompt, max_tokens=200)
        if not response:
            return signal.get('reasoning', '')

        text = response.strip()
        text = re.sub(r'```[a-z]*\n?', '', text)
        text = re.sub(r'```', '', text)

        sentences = re.split(r'[.!?]\s+', text)
        cleaned = '. '.join(s.strip() for s in sentences[:4] if s.strip())
        if cleaned and not cleaned.endswith('.'):
            cleaned += '.'

        return cleaned if cleaned else signal.get('reasoning', '')

    async def generate_briefing_comment(self, outlook: Dict) -> str:
        if not self.enabled:
            return ""

        try:
            assets_summary = []
            for o in outlook.get('outlooks', [])[:7]:
                assets_summary.append(f"{o['topic_ru']} - {o['action']} ({o['confidence']}%)")

            best_long = outlook.get('best_long')
            best_short = outlook.get('best_short')

            market = outlook.get('market_overview', {})
            market_sentiment = market.get('market_sentiment', 'neutral') if market else 'unknown'

            prompt = f"""Ты трейдер-аналитик. Дай краткий прогноз на торговый день (3-4 предложения).

ФОНДОВЫЙ РЫНОК: {market_sentiment}

АКТИВЫ НА ДЕНЬ:
{chr(10).join('- ' + a for a in assets_summary)}

ЛУЧШИЙ ДЛЯ ПОКУПКИ: {best_long['topic_ru'] if best_long else 'нет'}
ЛУЧШИЙ ДЛЯ ПРОДАЖИ: {best_short['topic_ru'] if best_short else 'нет'}

Напиши:
1. Общий настрой рынка сегодня
2. На что обратить внимание
3. Главное предупреждение о рисках

Кратко, по делу, на русском языке."""

            response = await self._call_model(prompt, max_tokens=250)
            return response if response else ""
        except Exception as e:
            logger.warning(f"🤖 AI брифинг недоступен: {e}")
            return ""

    def _empty_ai_result(self) -> Dict:
        return {
            'ai_summary': '', 'key_drivers': [], 'risk_factors': [],
            'sentiment_ai': 'neutral', 'confidence_ai': 0, 'ai_available': False
        }

    def get_stats(self) -> Dict:
        avg = (self.stats['total_time'] / self.stats['success']
               if self.stats['success'] > 0 else 0)
        return {
            'calls': self.stats['calls'],
            'success': self.stats['success'],
            'failed': self.stats['failed'],
            'cache_hits': self.stats['cache_hits'],
            'success_rate': round(self.stats['success'] / max(self.stats['calls'], 1) * 100, 1),
            'avg_response_time': round(avg, 1)
        }


# ============================================================================
# DATABASE MANAGER
# ============================================================================
class DatabaseManager:
    def __init__(self):
        self.dbname = os.getenv('DB_NAME', 'trading_bot')
        self.user = os.getenv('DB_USER', 'postgres')
        self.password = os.getenv('DB_PASSWORD', 'postgres')
        self.port = os.getenv('DB_PORT', '5432')
        self.host = os.getenv('DB_HOST', 'localhost')
        self.conn = None
        self.enabled = False
        self.init_db()

    def init_db(self):
        if not DB_AVAILABLE:
            return
        try:
            self.conn = psycopg2.connect(
                host=self.host, dbname=self.dbname, user=self.user,
                password=self.password, port=self.port, connect_timeout=5
            )
            cur = self.conn.cursor()
            self._create_tables(cur)
            self.conn.commit()
            cur.close()
            self.enabled = True
            logger.info(f"✅ БД: {self.host}:{self.port}")
        except Exception as e:
            logger.warning(f"⚠️ БД недоступна: {e}")

    def _create_tables(self, cur):
        cur.execute("""
            CREATE TABLE IF NOT EXISTS signals (
                id SERIAL PRIMARY KEY, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                topic VARCHAR(50), action VARCHAR(20), confidence INT, sentiment VARCHAR(20),
                sentiment_score FLOAT, news_count INT, reasoning TEXT, ai_analysis TEXT,
                price FLOAT, prediction JSONB, risk_level VARCHAR(20),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        try:
            cur.execute("ALTER TABLE signals ADD COLUMN IF NOT EXISTS ai_analysis TEXT")
        except:
            pass

        cur.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id SERIAL PRIMARY KEY, topic VARCHAR(50), direction VARCHAR(10),
                entry_price FLOAT, current_price FLOAT, size FLOAT, stop_loss FLOAT,
                take_profit FLOAT, open_time TIMESTAMP, close_time TIMESTAMP, pnl FLOAT,
                status VARCHAR(20) DEFAULT 'open', metadata JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS news (
                id SERIAL PRIMARY KEY, topic VARCHAR(50), title TEXT, url TEXT,
                published TIMESTAMP, sentiment VARCHAR(20), sentiment_score FLOAT,
                source VARCHAR(100), content TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(url)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id SERIAL PRIMARY KEY, topic VARCHAR(50), signal_hash VARCHAR(64),
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, UNIQUE(topic, signal_hash)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS market_overviews (
                id SERIAL PRIMARY KEY, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                market_sentiment VARCHAR(20), sentiment_score INT, ai_analysis TEXT,
                bullish_signals TEXT[], bearish_signals TEXT[], indices_data JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS opinions (
                id SERIAL PRIMARY KEY, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                topic VARCHAR(50), consensus VARCHAR(20), bullish_pct INT, bearish_pct INT,
                top_bull_arg TEXT, top_bear_arg TEXT, key_quote TEXT, confidence INT,
                opinions_count INT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS watchlist (
                id SERIAL PRIMARY KEY,
                ticker VARCHAR(50) UNIQUE NOT NULL,
                display_name VARCHAR(100),
                coingecko_id VARCHAR(100),
                category VARCHAR(50) DEFAULT 'crypto',
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                added_by VARCHAR(100),
                active BOOLEAN DEFAULT true
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS assistant_history (
                id SERIAL PRIMARY KEY,
                user_message TEXT,
                assistant_response TEXT,
                command VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    def save_signal(self, signal_data: Dict):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO signals (topic, action, confidence, sentiment, sentiment_score,
                    news_count, reasoning, ai_analysis, price, prediction, risk_level)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                signal_data['topic'], signal_data['action'], signal_data['confidence'],
                signal_data.get('sentiment'), signal_data.get('sentiment_score'),
                signal_data.get('news_count', 0), signal_data.get('reasoning', ''),
                signal_data.get('ai_analysis', ''), signal_data.get('price', 0),
                Json(signal_data.get('prediction', {})), signal_data.get('risk_level', 'unknown')
            ))
            self.conn.commit()
            cur.close()
        except Exception as e:
            logger.error(f"❌ Ошибка сигнала: {e}")

    def save_position(self, position_data: Dict):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO positions (topic, direction, entry_price, current_price, size,
                    stop_loss, take_profit, open_time, metadata)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                position_data['topic'], position_data['direction'], position_data['entry_price'],
                position_data['current_price'], position_data['size'], position_data.get('stop_loss'),
                position_data.get('take_profit'), position_data.get('open_time', datetime.now()),
                Json(position_data.get('metadata', {}))
            ))
            self.conn.commit()
            cur.close()
        except Exception as e:
            logger.error(f"❌ Ошибка позиции: {e}")

    def close_position(self, topic: str, close_price: float, pnl: float, metadata: Dict = None):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("""
                UPDATE positions SET close_time = NOW(), current_price = %s, pnl = %s,
                    status = 'closed', metadata = metadata || %s
                WHERE topic = %s AND status = 'open'
            """, (close_price, pnl, Json(metadata or {}), topic))
            self.conn.commit()
            cur.close()
        except Exception as e:
            logger.error(f"❌ Ошибка закрытия: {e}")

    def save_news(self, news_data: Dict):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO news (topic, title, url, published, sentiment, sentiment_score, source, content)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (url) DO NOTHING
            """, (
                news_data['topic'], news_data['title'], news_data['url'],
                news_data.get('published', datetime.now()), news_data.get('sentiment', 'neutral'),
                news_data.get('sentiment_score', 0.5), news_data.get('source', 'unknown'),
                news_data.get('content', '')
            ))
            self.conn.commit()
            cur.close()
        except:
            pass

    def save_market_overview(self, overview: Dict):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO market_overviews (market_sentiment, sentiment_score, ai_analysis,
                    bullish_signals, bearish_signals, indices_data)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                overview.get('market_sentiment', 'neutral'),
                overview.get('sentiment_score', 50),
                overview.get('ai_analysis', ''),
                overview.get('bullish_signals', []),
                overview.get('bearish_signals', []),
                Json(overview.get('indices', {}))
            ))
            self.conn.commit()
            cur.close()
        except Exception as e:
            logger.error(f"❌ Ошибка market overview: {e}")

    def save_opinion(self, topic: str, opinion_data: Dict):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO opinions (topic, consensus, bullish_pct, bearish_pct,
                    top_bull_arg, top_bear_arg, key_quote, confidence, opinions_count)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                topic,
                opinion_data.get('consensus', 'neutral'),
                opinion_data.get('bullish_pct', 50),
                opinion_data.get('bearish_pct', 50),
                opinion_data.get('top_bull_arg', ''),
                opinion_data.get('top_bear_arg', ''),
                opinion_data.get('key_quote', ''),
                opinion_data.get('confidence', 50),
                opinion_data.get('opinions_count', 0)
            ))
            self.conn.commit()
            cur.close()
        except Exception as e:
            logger.error(f"❌ Ошибка opinion: {e}")

    def is_notification_sent(self, topic: str, signal_hash: str) -> bool:
        if not self.enabled:
            return False
        try:
            cur = self.conn.cursor()
            cur.execute("SELECT id FROM notifications WHERE topic = %s AND signal_hash = %s",
                       (topic, signal_hash))
            result = cur.fetchone()
            cur.close()
            return result is not None
        except:
            return False

    def save_notification(self, topic: str, signal_hash: str):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO notifications (topic, signal_hash) VALUES (%s, %s)",
                       (topic, signal_hash))
            self.conn.commit()
            cur.close()
        except:
            pass

    def get_stats(self) -> Dict:
        if not self.enabled:
            return {}
        try:
            cur = self.conn.cursor()
            cur.execute("SELECT COUNT(*) FROM signals")
            total_signals = cur.fetchone()[0]
            cur.execute("""
                SELECT COUNT(*) FILTER (WHERE pnl > 0), COUNT(*) FILTER (WHERE pnl < 0), COUNT(*)
                FROM positions WHERE status = 'closed'
            """)
            result = cur.fetchone()
            wins, losses, total = result[0] or 0, result[1] or 0, result[2] or 0
            win_rate = (wins / total * 100) if total > 0 else 0
            cur.execute("SELECT COALESCE(SUM(pnl), 0) FROM positions WHERE status = 'closed'")
            total_pnl = cur.fetchone()[0] or 0
            cur.execute("SELECT COUNT(*) FROM positions WHERE status = 'open'")
            open_count = cur.fetchone()[0]
            cur.close()
            return {
                'total_signals': total_signals, 'wins': wins, 'losses': losses,
                'total_trades': total, 'win_rate': round(win_rate, 2),
                'total_pnl': round(total_pnl, 2), 'current_positions': open_count
            }
        except:
            return {}

    def get_watchlist(self) -> List[Dict]:
        if not self.enabled:
            return []
        try:
            cur = self.conn.cursor()
            cur.execute("""
                SELECT ticker, display_name, coingecko_id, category, added_by
                FROM watchlist WHERE active = true ORDER BY added_at
            """)
            rows = cur.fetchall()
            cur.close()
            return [
                {
                    'ticker': r[0], 'display_name': r[1],
                    'coingecko_id': r[2], 'category': r[3], 'added_by': r[4]
                }
                for r in rows
            ]
        except Exception as e:
            logger.error(f"❌ Ошибка get_watchlist: {e}")
            return []

    def add_to_watchlist(self, ticker: str, display_name: str,
                         coingecko_id: str, category: str = 'crypto',
                         added_by: str = 'ai_assistant') -> bool:
        if not self.enabled:
            return False
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO watchlist (ticker, display_name, coingecko_id, category, added_by)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (ticker) DO UPDATE SET active = true, coingecko_id = %s
            """, (ticker, display_name, coingecko_id, category, added_by, coingecko_id))
            self.conn.commit()
            cur.close()
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка add_to_watchlist: {e}")
            return False

    def remove_from_watchlist(self, ticker: str) -> bool:
        if not self.enabled:
            return False
        try:
            cur = self.conn.cursor()
            cur.execute("UPDATE watchlist SET active = false WHERE ticker = %s", (ticker,))
            self.conn.commit()
            cur.close()
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка remove_from_watchlist: {e}")
            return False

    def save_assistant_interaction(self, user_message: str, assistant_response: str, command: str):
        if not self.enabled:
            return
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO assistant_history (user_message, assistant_response, command)
                VALUES (%s, %s, %s)
            """, (user_message, assistant_response, command))
            self.conn.commit()
            cur.close()
        except:
            pass


# ============================================================================
# PRICE PROVIDER
# ============================================================================
class PriceProvider:
    YAHOO_TICKERS = {
        'нефть': 'BZ=F',
        'золото': 'GC=F',
        'рубль-доллар': 'USDRUB=X',
        'сбербанк': 'SBER.ME',
        'usdt': 'USDT-USD',
        'usdc': 'USDC-USD',
        'bitcoin': 'BTC-USD',
        'ethereum': 'ETH-USD',
    }

    COINGECKO_IDS = {
        'usdt': 'tether',
        'usdc': 'usd-coin',
        'bitcoin': 'bitcoin',
        'ethereum': 'ethereum',
        'sbgd': os.getenv('CUSTOM_TOKEN_1_COINGECKO_ID', 'sbgd'),
    }

    FALLBACK_TICKERS = {
        'сбербанк': 'SBNC.RM',
        'нефть': 'CL=F',
    }

    FALLBACK_PRICES = {
        'нефть': 70.0,
        'золото': 2350.0,
        'рубль-доллар': 92.0,
        'сбербанк': 280.0,
        'usdt': 1.0,
        'usdc': 1.0,
        'bitcoin': 95000.0,
        'ethereum': 3200.0,
        'sbgd': 0.001,
    }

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

    YAHOO_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json,text/html,application/xhtml+xml',
        'Accept-Language': 'en-US,en;q=0.9,ru;q=0.8',
        'Cache-Control': 'no-cache',
        'Pragma': 'no-cache',
    }

    def __init__(self):
        self.cache = {}
        self.last_update = {}
        self.failed_tickers = set()

    async def get_history(self, topic: str, session: ClientSession) -> Optional[pd.DataFrame]:
        now = time.time()
        cache_key = f"history_{topic}"

        cache_ttl = 600
        if topic in self.COINGECKO_IDS and self.COINGECKO_IDS[topic]:
            cache_ttl = int(os.getenv('TOKEN_CACHE_MINUTES', '5')) * 60

        if cache_key in self.cache and now - self.last_update.get(cache_key, 0) < cache_ttl:
            return self.cache[cache_key]

        coingecko_id = self.COINGECKO_IDS.get(topic)
        data = None
        if coingecko_id:
            data = await self._fetch_coingecko(coingecko_id, session)

        if data is None or data.empty:
            ticker = self.YAHOO_TICKERS.get(topic)
            data = await self._fetch_yahoo_with_retry(ticker, session) if ticker else None

        if (data is None or data.empty) and topic in self.FALLBACK_TICKERS:
            alt_ticker = self.FALLBACK_TICKERS[topic]
            logger.info(f"🔄 {topic}: пробую альтернативный тикер {alt_ticker}")
            data = await self._fetch_yahoo_with_retry(alt_ticker, session)

        if data is None or data.empty:
            data = await self._fetch_twelve_data(topic, session)

        if data is not None and not data.empty:
            self.cache[cache_key] = data
            self.last_update[cache_key] = now
            return data

        logger.warning(f"⚠️ {topic}: все источники данных недоступны, используем fallback")
        return None

    async def _fetch_coingecko(self, coin_id: str, session: ClientSession) -> Optional[pd.DataFrame]:
        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
        params = {
            'vs_currency': 'usd',
            'days': 90,
            'interval': 'daily'
        }
        headers = {
            'User-Agent': 'TradingBot/1.0',
            'Accept': 'application/json'
        }

        try:
            async with session.get(url, params=params, headers=headers,
                                   timeout=aiohttp.ClientTimeout(total=10)) as resp:

                if resp.status == 429:
                    logger.warning(f"⚠️ CoinGecko rate limit для {coin_id}")
                    await asyncio.sleep(10)
                    return None

                if resp.status != 200:
                    logger.debug(f"CoinGecko {coin_id}: HTTP {resp.status}")
                    return None

                data = await resp.json()
                prices = data.get('prices', [])

                if len(prices) < 5:
                    logger.warning(f"⚠️ CoinGecko {coin_id}: мало данных ({len(prices)})")
                    return None

                df = pd.DataFrame(prices, columns=['timestamp', 'Close'])
                df['Date'] = pd.to_datetime(df['timestamp'], unit='ms')
                df.set_index('Date', inplace=True)

                df['Open'] = df['Close']
                df['High'] = df['Close'] * 1.02
                df['Low'] = df['Close'] * 0.98
                df['Volume'] = 0

                ohlc_data = await self._fetch_coingecko_ohlc(coin_id, session)
                if ohlc_data is not None and not ohlc_data.empty:
                    for idx in ohlc_data.index:
                        if idx in df.index:
                            df.loc[idx, ['Open', 'High', 'Low', 'Close']] = ohlc_data.loc[idx]

                df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
                df = df.dropna()

                if len(df) > 0:
                    logger.info(f"✅ {coin_id}: получено {len(df)} дней из CoinGecko")
                return df

        except Exception as e:
            logger.debug(f"CoinGecko error {coin_id}: {e}")
            return None

    async def _fetch_coingecko_ohlc(self, coin_id: str, session: ClientSession) -> Optional[pd.DataFrame]:
        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/ohlc"
        params = {
            'vs_currency': 'usd',
            'days': 30
        }
        headers = {
            'User-Agent': 'TradingBot/1.0',
            'Accept': 'application/json'
        }

        try:
            async with session.get(url, params=params, headers=headers,
                                   timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status != 200:
                    return None

                data = await resp.json()
                if not data:
                    return None

                df = pd.DataFrame(data, columns=['timestamp', 'Open', 'High', 'Low', 'Close'])
                df['Date'] = pd.to_datetime(df['timestamp'], unit='ms')
                df.set_index('Date', inplace=True)
                df = df.drop(columns=['timestamp'])

                if len(df) > 30:
                    df = df.resample('D').agg({
                        'Open': 'first',
                        'High': 'max',
                        'Low': 'min',
                        'Close': 'last'
                    }).dropna()

                return df

        except Exception as e:
            logger.debug(f"CoinGecko OHLC error {coin_id}: {e}")
            return None

    async def _fetch_coingecko_price(self, coin_id: str, session: ClientSession) -> Optional[float]:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            'ids': coin_id,
            'vs_currencies': 'usd'
        }
        headers = {
            'User-Agent': 'TradingBot/1.0',
            'Accept': 'application/json'
        }

        try:
            async with session.get(url, params=params, headers=headers,
                                   timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status != 200:
                    return None

                data = await resp.json()
                price = data.get(coin_id, {}).get('usd')
                return float(price) if price else None

        except Exception as e:
            logger.debug(f"CoinGecko price error {coin_id}: {e}")
            return None

    async def _fetch_yahoo_with_retry(self, ticker: str, session: ClientSession,
                                       max_retries: int = 2) -> Optional[pd.DataFrame]:
        if not ticker:
            return None

        for attempt in range(max_retries):
            try:
                result = await self._fetch_yahoo_single(ticker, session)
                if result is not None and not result.empty:
                    return result

                if attempt < max_retries - 1:
                    await asyncio.sleep(1 + attempt)

            except Exception as e:
                logger.debug(f"Yahoo attempt {attempt + 1} failed for {ticker}: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(1)

        return None

    async def _fetch_yahoo_single(self, ticker: str, session: ClientSession) -> Optional[pd.DataFrame]:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        params = {'range': '3mo', 'interval': '1d', 'includePrePost': 'false'}

        try:
            async with session.get(url, params=params, headers=self.YAHOO_HEADERS,
                                   timeout=aiohttp.ClientTimeout(total=12)) as resp:

                if resp.status == 429:
                    logger.warning(f"⚠️ {ticker}: Yahoo rate limit, ждём 5 сек")
                    await asyncio.sleep(5)
                    return None

                if resp.status != 200:
                    logger.debug(f"Yahoo {ticker}: HTTP {resp.status}")
                    return None

                data = await resp.json()
                result = data.get('chart', {}).get('result', [])

                if not result:
                    error = data.get('chart', {}).get('error', {})
                    if error:
                        logger.warning(f"⚠️ {ticker}: Yahoo error: {error.get('description', 'unknown')}")
                    return None

                timestamps = result[0].get('timestamp', [])
                quotes = result[0].get('indicators', {}).get('quote', [{}])[0]

                if not timestamps or not quotes.get('close'):
                    return None

                df = pd.DataFrame({
                    'Date': pd.to_datetime(timestamps, unit='s'),
                    'Open': quotes.get('open', []),
                    'High': quotes.get('high', []),
                    'Low': quotes.get('low', []),
                    'Close': quotes.get('close', []),
                    'Volume': quotes.get('volume', [])
                }).dropna(subset=['Close'])

                df.set_index('Date', inplace=True)

                if len(df) < 5:
                    logger.warning(f"⚠️ {ticker}: слишком мало данных ({len(df)} свечей)")
                    return None

                logger.debug(f"✅ {ticker}: получено {len(df)} свечей")
                return df

        except asyncio.TimeoutError:
            logger.warning(f"⚠️ {ticker}: Yahoo timeout")
            return None
        except Exception as e:
            logger.debug(f"Yahoo error {ticker}: {e}")
            return None

    async def _fetch_twelve_data(self, topic: str, session: ClientSession) -> Optional[pd.DataFrame]:
        api_key = os.getenv('TWELVE_DATA_KEY', '')
        if not api_key:
            return None

        symbols = {
            'нефть': 'BCO/USD',
            'золото': 'XAU/USD',
            'рубль-доллар': 'USD/RUB',
            'сбербанк': 'SBER.ME',
            'bitcoin': 'BTC/USD',
            'ethereum': 'ETH/USD',
        }
        symbol = symbols.get(topic)
        if not symbol:
            return None

        url = "https://api.twelvedata.com/time_series"
        params = {
            'symbol': symbol,
            'interval': '1day',
            'outputsize': 90,
            'apikey': api_key
        }

        try:
            async with session.get(url, params=params,
                                   timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
                if 'values' not in data:
                    return None

                df = pd.DataFrame(data['values'])
                df['date'] = pd.to_datetime(df['datetime'])
                df = df.rename(columns={
                    'open': 'Open', 'high': 'High',
                    'low': 'Low', 'close': 'Close', 'volume': 'Volume'
                })
                for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                df = df.dropna(subset=['Close'])
                df.set_index('date', inplace=True)
                df = df.sort_index()

                if len(df) > 0:
                    logger.info(f"✅ {topic}: данные из Twelve Data ({len(df)} свечей)")
                return df
        except Exception as e:
            logger.debug(f"TwelveData error {topic}: {e}")
            return None

    async def get_current_price(self, topic: str, session: ClientSession) -> float:
        coingecko_id = self.COINGECKO_IDS.get(topic)
        if coingecko_id:
            price = await self._fetch_coingecko_price(coingecko_id, session)
            if price:
                return price

        data = await self.get_history(topic, session)
        if data is not None and not data.empty:
            try:
                return float(data['Close'].iloc[-1])
            except:
                pass
        return self.FALLBACK_PRICES.get(topic, 100.0)

    async def get_index_data(self, index_key: str, session: ClientSession) -> Dict:
        ticker = self.STOCK_INDICES.get(index_key)
        if not ticker:
            return {'available': False}

        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        params = {'range': '1mo', 'interval': '1d'}

        try:
            async with session.get(url, params=params, headers=self.YAHOO_HEADERS,
                                   timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status != 200:
                    return {'available': False}

                data = await resp.json()
                result = data.get('chart', {}).get('result', [])
                if not result:
                    return {'available': False}

                meta = result[0].get('meta', {})
                quotes = result[0].get('indicators', {}).get('quote', [{}])[0]
                closes = [c for c in quotes.get('close', []) if c is not None]

                if not closes:
                    return {'available': False}

                current = closes[-1]
                prev = closes[-2] if len(closes) > 1 else current
                change_pct = ((current - prev) / prev * 100) if prev != 0 else 0

                week_ago = closes[-5] if len(closes) >= 5 else closes[0]
                week_change_pct = ((current - week_ago) / week_ago * 100) if week_ago != 0 else 0

                return {
                    'available': True,
                    'name': meta.get('shortName', index_key),
                    'current': current,
                    'change_pct': round(change_pct, 2),
                    'week_change_pct': round(week_change_pct, 2),
                    'currency': meta.get('currency', 'USD'),
                }
        except Exception as e:
            logger.debug(f"Index error {index_key}: {e}")
            return {'available': False}


# ============================================================================
# TECHNICAL ANALYZER
# ============================================================================
class TechnicalAnalyzer:
    def __init__(self, price_provider: PriceProvider):
        self.provider = price_provider

    async def analyze(self, topic: str, session: ClientSession) -> Dict:
        data = await self.provider.get_history(topic, session)

        if data is None or data.empty or len(data) < 5:
            price = self.provider.FALLBACK_PRICES.get(topic, 100.0)
            return {
                'price': price, 'rsi': 50.0, 'atr': price * 0.015,
                'sma20': price, 'sma50': price, 'ema12': price, 'ema26': price,
                'stochastic_k': 50.0, 'stochastic_d': 50.0,
                'ema_cross': 'none', 'ema_cross_signal': 0,
                'trend': 'unknown (нет данных)',
                'bollinger': {'upper': price * 1.05, 'middle': price, 'lower': price * 0.95},
                'levels': {'support': [price * 0.95], 'resistance': [price * 1.05]},
                'data_available': True, 'is_fallback': True
            }

        price = float(data['Close'].iloc[-1])
        stoch_k, stoch_d = self._stochastic(data)
        ema_cross, ema_signal = self._ema_cross(data)

        return {
            'price': price,
            'rsi': self._rsi(data),
            'atr': self._atr(data),
            'sma20': self._sma(data, 20),
            'sma50': self._sma(data, min(50, len(data))),
            'ema12': self._ema(data, 12),
            'ema26': self._ema(data, 26),
            'stochastic_k': stoch_k,
            'stochastic_d': stoch_d,
            'ema_cross': ema_cross,
            'ema_cross_signal': ema_signal,
            'trend': self._trend(data),
            'bollinger': self._bollinger(data),
            'levels': self._levels(data),
            'data_available': True,
            'is_fallback': False,
            'history_days': len(data)
        }

    def _rsi(self, data, period=14):
        if len(data) < period + 1: return 50.0
        try:
            delta = data['Close'].diff()
            gain = delta.where(delta > 0, 0).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return float(rsi.iloc[-1])
        except: return 50.0

    def _stochastic(self, data, k_period=14, d_period=3):
        if len(data) < k_period + 1:
            return 50.0, 50.0
        try:
            low_min = data['Low'].rolling(window=k_period).min()
            high_max = data['High'].rolling(window=k_period).max()
            range_hl = high_max - low_min
            range_hl = range_hl.replace(0, 1e-10)
            k = 100 * (data['Close'] - low_min) / range_hl
            d = k.rolling(window=d_period).mean()
            return float(k.iloc[-1]), float(d.iloc[-1])
        except Exception as e:
            logger.debug(f"Stochastic error: {e}")
            return 50.0, 50.0

    def _ema_cross(self, data, fast_period=12, slow_period=26):
        if len(data) < slow_period + 3:
            return 'none', 0
        try:
            ema_fast = data['Close'].ewm(span=fast_period, adjust=False).mean()
            ema_slow = data['Close'].ewm(span=slow_period, adjust=False).mean()
            diff = ema_fast - ema_slow

            for i in range(1, 4):
                if len(diff) > i + 1:
                    if diff.iloc[-i] > 0 and diff.iloc[-i-1] < 0:
                        return 'bullish', 1
                    if diff.iloc[-i] < 0 and diff.iloc[-i-1] > 0:
                        return 'bearish', -1

            if diff.iloc[-1] > 0:
                return 'bullish_trend', 0.5
            elif diff.iloc[-1] < 0:
                return 'bearish_trend', -0.5
            return 'none', 0
        except Exception as e:
            logger.debug(f"EMA cross error: {e}")
            return 'none', 0

    def _atr(self, data, period=14):
        if len(data) < period + 1: return float(data['Close'].iloc[-1] * 0.015)
        try:
            tr = pd.concat([
                data['High'] - data['Low'],
                abs(data['High'] - data['Close'].shift()),
                abs(data['Low'] - data['Close'].shift())
            ], axis=1).max(axis=1)
            return float(tr.rolling(window=period).mean().iloc[-1])
        except: return float(data['Close'].iloc[-1] * 0.015)

    def _sma(self, data, period):
        try: return float(data['Close'].rolling(window=period).mean().iloc[-1])
        except: return 0

    def _ema(self, data, period):
        try: return float(data['Close'].ewm(span=period, adjust=False).mean().iloc[-1])
        except: return 0

    def _bollinger(self, data):
        try:
            sma = data['Close'].rolling(window=20).mean()
            std = data['Close'].rolling(window=20).std()
            return {'upper': float((sma + std * 2).iloc[-1]),
                    'middle': float(sma.iloc[-1]),
                    'lower': float((sma - std * 2).iloc[-1])}
        except: return {'upper': 0, 'middle': 0, 'lower': 0}

    def _trend(self, data):
        if len(data) < 20: return "unknown"
        try:
            p = float(data['Close'].iloc[-1])
            s20 = self._sma(data, 20)
            s50 = self._sma(data, min(50, len(data)))
            if p > s20 > s50: return "bullish (восходящий)"
            elif p < s20 < s50: return "bearish (нисходящий)"
            elif p > s20: return "neutral-bullish"
            elif p < s20: return "neutral-bearish"
            return "sideways (боковик)"
        except: return "unknown"

    def _levels(self, data):
        try:
            lows = sorted(data['Low'].values[-20:])[:3]
            highs = sorted(data['High'].values[-20:], reverse=True)[:3]
            return {'support': [float(l) for l in lows], 'resistance': [float(h) for h in highs]}
        except: return {'support': [], 'resistance': []}


# ============================================================================
# NEWS AGGREGATOR
# ============================================================================
class NewsAggregator:
    def __init__(self):
        self.db = DatabaseManager()
        self.rss_feeds = {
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
            'сбербанк': [
                'https://news.google.com/rss/search?q=sberbank+OR+sber+stock&hl=en-US&gl=US&ceid=US:en',
                'https://news.google.com/rss/search?q=сбербанк+акции&hl=ru&gl=RU&ceid=RU:ru',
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
            'sbgd': [
                'https://news.google.com/rss/search?q=sbgd+token+OR+sbgd+crypto&hl=en-US&gl=US&ceid=US:en',
                'https://news.google.com/rss/search?q=sbgd&hl=ru&gl=RU&ceid=RU:ru',
            ],
            'stock_market': [
                'https://news.google.com/rss/search?q=stock+market+OR+sp500+OR+nasdaq&hl=en-US&gl=US&ceid=US:en',
                'https://news.google.com/rss/search?q=фондовый+рынок+акции&hl=ru&gl=RU&ceid=RU:ru',
                'https://news.google.com/rss/search?q=fed+rate+OR+interest+rates&hl=en-US&gl=US&ceid=US:en',
            ],
        }
        self.keywords = {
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
            'сбербанк': {
                'positive': ['прибыль', 'рост', 'дивиденды', 'profit', 'growth', 'upgrade'],
                'negative': ['убыток', 'падение', 'санкции', 'downgrade']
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
            'sbgd': {
                'positive': ['рост', 'ралли', 'листинг', 'партнёрство', 'обновление', 'запуск',
                             'bullish', 'rally', 'listing', 'partnership', 'launch', 'upgrade',
                             'buy', 'surge', 'record', 'adoption', 'milestone'],
                'negative': ['падение', 'взлом', 'скам', 'проблемы', 'запрет', 'delisting',
                             'dump', 'crash', 'hack', 'scam', 'exploit', 'ban', 'risk',
                             'sell-off', 'concerns', 'weak']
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

    async def fetch_news(self, topic: str) -> List[Dict]:
        news_list = []
        for feed_url in self.rss_feeds.get(topic, []):
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries[:8]:
                    title = entry.get('title', '').strip()
                    if not title: continue
                    pub_date = datetime.now()
                    if entry.get('published'):
                        try:
                            parsed_dt = parsedate_to_datetime(entry['published'])
                            pub_date = parsed_dt.replace(tzinfo=None) if parsed_dt.tzinfo else parsed_dt
                        except: pass
                    summary = re.sub('<[^<]+?>', '', entry.get('summary', entry.get('description', '')))
                    news_list.append({
                        'topic': topic, 'title': title, 'url': entry.get('link', ''),
                        'published': pub_date, 'source': feed.feed.get('title', '')[:100],
                        'content': (summary or title)[:500]
                    })
            except Exception as e:
                logger.warning(f"⚠️ RSS error: {e}")

        seen, unique = set(), []
        for n in news_list:
            key = n['title'][:50].lower()
            if key not in seen:
                seen.add(key)
                unique.append(n)

        cutoff = datetime.now() - timedelta(hours=24)
        recent = [n for n in unique if n['published'] > cutoff]
        logger.info(f"📰 {topic}: {len(recent)} свежих из {len(unique)}")
        return recent if recent else unique[:10]

    def analyze_sentiment(self, topic: str, news_list: List[Dict]) -> Dict:
        if not news_list:
            return {'sentiment': 'neutral', 'score': 0.5, 'count': 0,
                   'positive_factors': [], 'negative_factors': [], 'key_factors': []}
        kws = self.keywords.get(topic, {'positive': [], 'negative': []})
        pos_f, neg_f, key_f = [], [], []
        for news in news_list:
            text = f"{news['title']} {news.get('content', '')}".lower()
            pos = [w for w in kws['positive'] if w in text]
            neg = [w for w in kws['negative'] if w in text]
            if pos:
                pos_f.extend(pos)
                key_f.append(f"📈 {news['title'][:60]}")
            if neg:
                neg_f.extend(neg)
                key_f.append(f"📉 {news['title'][:60]}")
        key_f = list(dict.fromkeys(key_f))[:5]
        ps, ns = len(pos_f), len(neg_f)
        if ps + ns == 0:
            return {'sentiment': 'neutral', 'score': 0.5, 'count': len(news_list),
                   'positive_factors': [], 'negative_factors': [], 'key_factors': key_f}
        elif ps > ns * 1.5:
            sent, score = 'positive', min(0.5 + (ps / (ps + ns)) * 0.4, 0.95)
        elif ns > ps * 1.5:
            sent, score = 'negative', min(0.5 + (ns / (ps + ns)) * 0.4, 0.95)
        else:
            sent = 'neutral'
            score = 0.5 + (ps - ns) / (ps + ns + 1) * 0.3
            score = max(0.2, min(0.8, score))
        return {
            'sentiment': sent, 'score': score, 'count': len(news_list),
            'positive_factors': list(dict.fromkeys(pos_f))[:5],
            'negative_factors': list(dict.fromkeys(neg_f))[:5],
            'key_factors': key_f
        }


# ============================================================================
# ANALYST OPINION ANALYZER
# ============================================================================
class AnalystOpinionAnalyzer:
    OPINION_SOURCES = {
        'общий_рынок': [
            ('Reddit r/investing', 'https://www.reddit.com/r/investing/top/.rss?t=day&limit=15'),
            ('Reddit r/stocks', 'https://www.reddit.com/r/stocks/top/.rss?t=day&limit=15'),
            ('Reddit r/wallstreetbets', 'https://www.reddit.com/r/wallstreetbets/top/.rss?t=day&limit=15'),
        ],
        'крипта': [
            ('Reddit r/CryptoCurrency', 'https://www.reddit.com/r/CryptoCurrency/top/.rss?t=day&limit=15'),
            ('Reddit r/Bitcoin', 'https://www.reddit.com/r/Bitcoin/top/.rss?t=day&limit=15'),
            ('Reddit r/ethereum', 'https://www.reddit.com/r/ethereum/top/.rss?t=day&limit=15'),
        ],
        'альткоины': [
            ('Reddit r/CryptoCurrency', 'https://www.reddit.com/r/CryptoCurrency/top/.rss?t=day&limit=20'),
            ('Reddit r/altcoin', 'https://www.reddit.com/r/altcoin/top/.rss?t=day&limit=15'),
            ('Reddit r/CryptoMoonShots', 'https://www.reddit.com/r/CryptoMoonShots/top/.rss?t=day&limit=15'),
        ],
        'сырьё': [
            ('Reddit r/Commodities', 'https://www.reddit.com/r/Commodities/top/.rss?t=day&limit=10'),
            ('Reddit r/Gold', 'https://www.reddit.com/r/Gold/top/.rss?t=day&limit=10'),
        ],
        'россия': [
            ('Reddit r/RussianFinance', 'https://www.reddit.com/r/RussianFinance/top/.rss?t=day&limit=10'),
        ],
    }

    TOPIC_CATEGORIES = {
        'нефть': 'сырьё',
        'золото': 'сырьё',
        'рубль-доллар': 'россия',
        'сбербанк': 'россия',
        'usdt': 'крипта',
        'usdc': 'крипта',
        'bitcoin': 'крипта',
        'ethereum': 'крипта',
        'sbgd': 'альткоины',
        'stock_market': 'общий_рынок',
    }

    TOPIC_KEYWORDS = {
        'bitcoin': ['bitcoin', 'btc', 'биткоин', 'биток'],
        'ethereum': ['ethereum', 'eth', 'эфир', 'эфириум'],
        'золото': ['gold', 'золото', 'xau'],
        'нефть': ['oil', 'нефть', 'brent', 'брент', 'wti'],
        'сбербанк': ['sber', 'сбер', 'сбербанк'],
        'рубль-доллар': ['ruble', 'рубль', 'usd/rub', 'доллар'],
        'usdt': ['usdt', 'tether', 'тезер'],
        'usdc': ['usdc', 'circle'],
        'sbgd': ['sbgd', 'sbgd token', '$sbgd'],
    }

    def __init__(self, ai: OllamaAnalyzer):
        self.ai = ai
        self.enabled = os.getenv('ANALYZE_OPINIONS', 'true').lower() == 'true'
        self.opinion_weight = float(os.getenv('OPINION_WEIGHT', '0.15'))
        self.min_opinions = int(os.getenv('MIN_OPINIONS_FOR_SIGNAL', '3'))

        self.cache = {}
        self.cache_time = {}

        if self.enabled:
            logger.info(f"👥 Анализ мнений включён (вес: {self.opinion_weight})")

    async def fetch_opinions(self, topic: str, session: ClientSession) -> List[Dict]:
        if not self.enabled:
            return []

        now = time.time()
        if topic in self.cache and now - self.cache_time.get(topic, 0) < 3600:
            return self.cache[topic]

        category = self.TOPIC_CATEGORIES.get(topic, 'общий_рынок')
        sources = self.OPINION_SOURCES.get(category, [])

        opinions = []
        keywords = self.TOPIC_KEYWORDS.get(topic, [topic])

        for source_name, feed_url in sources:
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (TradingBot/1.0) feedparser'
                }

                async with session.get(feed_url, headers=headers,
                                       timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status != 200:
                        continue
                    content = await resp.text()

                feed = feedparser.parse(content)

                for entry in feed.entries[:10]:
                    title = entry.get('title', '').strip()
                    summary = entry.get('summary', entry.get('description', ''))
                    summary = re.sub('<[^<]+?>', '', summary)[:300]

                    if not title:
                        continue

                    text = f"{title} {summary}".lower()
                    if not any(kw.lower() in text for kw in keywords):
                        continue

                    opinions.append({
                        'title': title,
                        'content': summary,
                        'source': source_name,
                        'url': entry.get('link', ''),
                        'published': entry.get('published', ''),
                    })

            except Exception as e:
                logger.debug(f"Opinion fetch error {source_name}: {e}")

        self.cache[topic] = opinions
        self.cache_time[topic] = now

        logger.info(f"👥 {topic}: собрано {len(opinions)} мнений")
        return opinions

    async def analyze_opinions(self, topic: str, opinions: List[Dict]) -> Dict:
        if not self.enabled or len(opinions) < self.min_opinions:
            return {
                'available': False,
                'reason': f'Слишком мало мнений ({len(opinions)} < {self.min_opinions})'
            }

        opinions_text = "\n".join([
            f"- [{o['source']}] {o['title'][:80]}: {o['content'][:100]}"
            for o in opinions[:10]
        ])

        prompt = f"""Ты аналитик, изучающий мнения инвесторов и аналитиков про {topic.upper()}.

МНЕНИЯ ИЗ REDDIT И ФОРУМОВ:
{opinions_text}

Проанализируй общий консенсус и ответь СТРОГО в формате:

CONSENSUS: bullish или bearish или mixed или neutral
BULLISH_PCT: процент бычьих мнений (0-100)
BEARISH_PCT: процент медвежьих мнений (0-100)
TOP_BULL_ARG: главный аргумент за покупку
TOP_BEAR_ARG: главный аргумент против покупки
KEY_QUOTE: самая яркая цитата/мнение (коротко)
CONFIDENCE: уверенность консенсуса (0-100)

Не добавляй пояснений. Только эти 7 строк."""

        response = await self.ai._call_model(prompt, max_tokens=350)
        if not response:
            return {'available': False, 'reason': 'AI недоступен'}

        result = {
            'available': True,
            'topic': topic,
            'opinions_count': len(opinions),
            'consensus': 'neutral',
            'bullish_pct': 50,
            'bearish_pct': 50,
            'top_bull_arg': '',
            'top_bear_arg': '',
            'key_quote': '',
            'confidence': 50,
        }

        text = response.strip()
        text = re.sub(r'```[a-z]*\n?', '', text)
        text = re.sub(r'```', '', text)

        lines = [l.strip() for l in text.split('\n') if l.strip()]

        for line in lines:
            line_upper = line.upper()

            if line_upper.startswith('CONSENSUS:'):
                cons = line.split(':', 1)[1].strip().lower()
                if 'bull' in cons:
                    result['consensus'] = 'bullish'
                elif 'bear' in cons:
                    result['consensus'] = 'bearish'
                elif 'mixed' in cons:
                    result['consensus'] = 'mixed'
                else:
                    result['consensus'] = 'neutral'

            elif line_upper.startswith('BULLISH_PCT:'):
                match = re.search(r'(\d+)', line)
                if match:
                    result['bullish_pct'] = min(int(match.group(1)), 100)

            elif line_upper.startswith('BEARISH_PCT:'):
                match = re.search(r'(\d+)', line)
                if match:
                    result['bearish_pct'] = min(int(match.group(1)), 100)

            elif line_upper.startswith('TOP_BULL_ARG:'):
                result['top_bull_arg'] = line.split(':', 1)[1].strip()[:200]

            elif line_upper.startswith('TOP_BEAR_ARG:'):
                result['top_bear_arg'] = line.split(':', 1)[1].strip()[:200]

            elif line_upper.startswith('KEY_QUOTE:'):
                result['key_quote'] = line.split(':', 1)[1].strip()[:200]

            elif line_upper.startswith('CONFIDENCE:'):
                match = re.search(r'(\d+)', line)
                if match:
                    result['confidence'] = min(int(match.group(1)), 100)

        logger.info(f"👥 {topic}: консенсус {result['consensus']} "
                   f"(бычьи {result['bullish_pct']}% / медвежьи {result['bearish_pct']}%)")

        return result

    def get_market_overview_opinions(self, opinions_by_topic: Dict[str, Dict]) -> Dict:
        overview = {
            'total_opinions': 0,
            'topics_analyzed': 0,
            'bullish_topics': [],
            'bearish_topics': [],
            'mixed_topics': [],
            'key_quotes': [],
            'overall_sentiment': 'neutral',
        }

        for topic, data in opinions_by_topic.items():
            if not data.get('available'):
                continue

            overview['topics_analyzed'] += 1
            overview['total_opinions'] += data.get('opinions_count', 0)

            consensus = data.get('consensus', 'neutral')
            if consensus == 'bullish':
                overview['bullish_topics'].append({
                    'topic': topic,
                    'bullish_pct': data.get('bullish_pct', 0),
                    'top_arg': data.get('top_bull_arg', ''),
                })
            elif consensus == 'bearish':
                overview['bearish_topics'].append({
                    'topic': topic,
                    'bearish_pct': data.get('bearish_pct', 0),
                    'top_arg': data.get('top_bear_arg', ''),
                })
            elif consensus == 'mixed':
                overview['mixed_topics'].append(topic)

            if data.get('key_quote'):
                overview['key_quotes'].append({
                    'topic': topic,
                    'quote': data['key_quote'],
                })

        if overview['bullish_topics'] and not overview['bearish_topics']:
            overview['overall_sentiment'] = 'bullish'
        elif overview['bearish_topics'] and not overview['bullish_topics']:
            overview['overall_sentiment'] = 'bearish'
        elif overview['bullish_topics'] and overview['bearish_topics']:
            overview['overall_sentiment'] = 'mixed'

        return overview


# ============================================================================
# SIGNAL GENERATOR
# ============================================================================
class SignalGenerator:
    def __init__(self, balance: float):
        self.balance = balance
        self.db = DatabaseManager()

    def generate_signal(self, topic: str, topic_ru: str, technical: Dict,
                        sentiment_data: Dict, ai_news_data: Dict = None,
                        opinion_data: Dict = None) -> Dict:
        price = technical.get('price', 0)
        if price == 0: return None

        rsi = technical.get('rsi', 50)
        atr = technical.get('atr', price * 0.015)
        trend = technical.get('trend', 'unknown')
        sentiment = sentiment_data['sentiment']
        sentiment_score = sentiment_data['score']
        news_count = sentiment_data['count']

        stoch_k = technical.get('stochastic_k', 50)
        stoch_d = technical.get('stochastic_d', 50)
        ema_cross = technical.get('ema_cross', 'none')

        levels = technical.get('levels', {})
        support_levels = levels.get('support', [])
        resistance_levels = levels.get('resistance', [])

        tech_score = 0

        if rsi > 75: tech_score -= 0.5
        elif rsi > 70: tech_score -= 0.35
        elif rsi < 25: tech_score += 0.5
        elif rsi < 30: tech_score += 0.35
        elif rsi > 60: tech_score -= 0.1
        elif rsi < 40: tech_score += 0.1

        if stoch_k > 80: tech_score -= 0.25
        elif stoch_k > 70: tech_score -= 0.15
        elif stoch_k < 20: tech_score += 0.25
        elif stoch_k < 30: tech_score += 0.15

        if stoch_k > stoch_d and stoch_k < 50: tech_score += 0.1
        elif stoch_k < stoch_d and stoch_k > 50: tech_score -= 0.1

        if ema_cross == 'bullish': tech_score += 0.3
        elif ema_cross == 'bearish': tech_score -= 0.3
        elif ema_cross == 'bullish_trend': tech_score += 0.1
        elif ema_cross == 'bearish_trend': tech_score -= 0.1

        if 'bullish' in trend: tech_score += 0.2
        elif 'bearish' in trend: tech_score -= 0.2

        bb = technical.get('bollinger', {})
        if bb.get('lower', 0) > 0 and price < bb['lower']: tech_score += 0.2
        elif bb.get('upper', 0) > 0 and price > bb['upper']: tech_score -= 0.2

        news_score = (sentiment_score - 0.5) * 0.9 * min(news_count / 10, 1.5)

        ai_score = 0
        if ai_news_data and ai_news_data.get('ai_available'):
            ai_sent = ai_news_data.get('sentiment_ai', 'neutral')
            ai_conf = ai_news_data.get('confidence_ai', 50) / 100
            if ai_sent == 'bullish':
                ai_score = 0.2 * ai_conf
            elif ai_sent == 'bearish':
                ai_score = -0.2 * ai_conf
            if (ai_sent == 'bullish' and sentiment == 'positive') or \
               (ai_sent == 'bearish' and sentiment == 'negative'):
                news_score *= 1.3

        opinion_score = 0
        opinion_weight = float(os.getenv('OPINION_WEIGHT', '0.15'))
        if opinion_data and opinion_data.get('available'):
            consensus = opinion_data.get('consensus', 'neutral')
            confidence = opinion_data.get('confidence', 50) / 100

            if consensus == 'bullish':
                opinion_score = opinion_weight * confidence
            elif consensus == 'bearish':
                opinion_score = -opinion_weight * confidence
            elif consensus == 'mixed':
                bull = opinion_data.get('bullish_pct', 50)
                bear = opinion_data.get('bearish_pct', 50)
                opinion_score = opinion_weight * ((bull - bear) / 100) * 0.5

        total_score = tech_score + news_score + ai_score + opinion_score

        contradiction = False
        if rsi > 75 and total_score > 0.3: contradiction = True
        elif rsi < 25 and total_score < -0.3: contradiction = True
        if stoch_k > 85 and total_score > 0.3: contradiction = True
        elif stoch_k < 15 and total_score < -0.3: contradiction = True

        if contradiction:
            total_score *= 0.2

        opinion_conflict = False
        if opinion_data and opinion_data.get('available'):
            consensus = opinion_data.get('consensus', 'neutral')
            if (consensus == 'bearish' and tech_score > 0.3) or \
               (consensus == 'bullish' and tech_score < -0.3):
                opinion_conflict = True

        if total_score > 0.3 and rsi < 70:
            action, action_ru = 'LONG', 'ПОКУПКА (LONG)'
        elif total_score < -0.3 and rsi > 30:
            action, action_ru = 'SHORT', 'ПРОДАЖА (SHORT)'
        else:
            action, action_ru = 'HOLD', 'ОЖИДАНИЕ'

        base_conf = 50 + abs(total_score) * 50
        if news_count >= 5: base_conf += 5
        if news_count >= 10: base_conf += 5
        if abs(tech_score) > 0.5: base_conf += 10
        if ai_news_data and ai_news_data.get('ai_available'): base_conf += 5
        if opinion_data and opinion_data.get('available'): base_conf += 3
        if technical.get('is_fallback'): base_conf -= 25
        if contradiction: base_conf -= 30
        if opinion_conflict: base_conf -= 10
        confidence = int(max(0, min(95, base_conf)))

        if atr <= 0: atr = price * 0.015

        if topic in ['bitcoin', 'ethereum']:
            stop_mult, profit_mult = 2.0, 4.0
        elif topic in ['sbgd']:
            stop_mult, profit_mult = 2.5, 5.0
        elif topic in ['usdt', 'usdc']:
            stop_mult, profit_mult = 1.0, 2.0
        else:
            stop_mult, profit_mult = 1.5, 3.0

        entry_zone_mult = float(os.getenv('ENTRY_ZONE_ATR_MULT', '0.5'))

        if action == 'LONG':
            if support_levels:
                nearest_support = min(support_levels, key=lambda x: abs(x - price))
                entry_ideal = (price + nearest_support) / 2
            else:
                entry_ideal = price - atr * 0.3

            entry_zone_low = entry_ideal - atr * entry_zone_mult
            entry_zone_high = entry_ideal + atr * entry_zone_mult

            sl = price - atr * stop_mult
            tp1 = price + atr * profit_mult * 0.5
            tp2 = price + atr * profit_mult * 0.75
            tp3 = price + atr * profit_mult

            cancel_level = sl + atr * 0.5

        elif action == 'SHORT':
            if resistance_levels:
                nearest_resistance = min(resistance_levels, key=lambda x: abs(x - price))
                entry_ideal = (price + nearest_resistance) / 2
            else:
                entry_ideal = price + atr * 0.3

            entry_zone_low = entry_ideal - atr * entry_zone_mult
            entry_zone_high = entry_ideal + atr * entry_zone_mult

            sl = price + atr * stop_mult
            tp1 = price - atr * profit_mult * 0.5
            tp2 = price - atr * profit_mult * 0.75
            tp3 = price - atr * profit_mult

            cancel_level = sl - atr * 0.5

        else:
            entry_ideal = price
            entry_zone_low = price - atr
            entry_zone_high = price + atr
            sl = price - atr * stop_mult
            tp1 = price + atr * profit_mult * 0.5
            tp2 = price + atr * profit_mult * 0.75
            tp3 = price + atr * profit_mult
            cancel_level = sl

        if action == 'LONG':
            risk = entry_ideal - sl
        elif action == 'SHORT':
            risk = sl - entry_ideal
        else:
            risk = atr * stop_mult

        max_risk = self.balance * 0.02
        if risk > 0:
            size = max_risk / risk
            size_pct = (size * price / self.balance) * 100
        else:
            size, size_pct = 0, 0

        if action == 'LONG':
            exp_move, dir_ru = (tp3 - price) / price * 100, 'рост'
        elif action == 'SHORT':
            exp_move, dir_ru = (price - tp3) / price * 100, 'падение'
        else:
            exp_move, dir_ru = 0, 'консолидация'

        vol_pct = (atr / price * 100) if price > 0 else 1.5
        if vol_pct > 3: horizon = "1-3 дня"
        elif vol_pct > 1.5: horizon = "3-7 дней"
        else: horizon = "1-2 недели"

        if topic in ['bitcoin', 'ethereum', 'sbgd']:
            signal_validity = "24-48 часов"
        elif topic in ['usdt', 'usdc']:
            signal_validity = "1-3 дня"
        else:
            signal_validity = "3-5 дней"

        if confidence > 70 and abs(total_score) > 0.5:
            risk_lvl = {'level': 'НИЗКИЙ', 'emoji': '🟢'}
        elif confidence > 55:
            risk_lvl = {'level': 'СРЕДНИЙ', 'emoji': '🟡'}
        else:
            risk_lvl = {'level': 'ВЫСОКИЙ', 'emoji': '🔴'}

        reasoning_details = []

        if rsi < 30:
            reasoning_details.append("RSI в зоне перепроданности — потенциал отскока")
        elif rsi > 70:
            reasoning_details.append("RSI в зоне перекупленности — риск коррекции")

        if stoch_k < 20:
            reasoning_details.append("Stochastic показывает перепроданность")
        elif stoch_k > 80:
            reasoning_details.append("Stochastic показывает перекупленность")

        if ema_cross == 'bullish':
            reasoning_details.append("Свежее бычье пересечение EMA — сигнал на покупку")
        elif ema_cross == 'bearish':
            reasoning_details.append("Свежее медвежье пересечение EMA — сигнал на продажу")

        if 'bullish' in trend:
            reasoning_details.append("Цена выше скользящих средних — восходящий тренд")
        elif 'bearish' in trend:
            reasoning_details.append("Цена ниже скользящих средних — нисходящий тренд")

        if sentiment == 'positive' and news_count >= 3:
            reasoning_details.append(f"Позитивный новостной фон ({news_count} новостей)")
        elif sentiment == 'negative' and news_count >= 3:
            reasoning_details.append(f"Негативный новостной фон ({news_count} новостей)")

        if opinion_data and opinion_data.get('available'):
            bull_pct = opinion_data.get('bullish_pct', 50)
            bear_pct = opinion_data.get('bearish_pct', 50)
            if bull_pct > 65:
                reasoning_details.append(f"Сообщество настроено бычьё ({bull_pct}% за)")
            elif bear_pct > 65:
                reasoning_details.append(f"Сообщество настроено медвежье ({bear_pct}% против)")

        risk_factors = []
        if contradiction:
            risk_factors.append("Индикаторы показывают противоречивые сигналы")
        if opinion_conflict:
            risk_factors.append("Мнения сообщества расходятся с теханализом")
        if technical.get('is_fallback'):
            risk_factors.append("Нет реальных рыночных данных — сигнал менее надёжен")
        if news_count < 3:
            risk_factors.append("Мало новостей для подтверждения")
        if rsi > 65 and action == 'LONG':
            risk_factors.append("Высокий RSI — вход рискованный")
        if rsi < 35 and action == 'SHORT':
            risk_factors.append("Низкий RSI — шорт рискованный")

        if action == 'LONG':
            cancel_condition = f"Закрытие цены ниже ${cancel_level:.6f} (пробой поддержки)"
        elif action == 'SHORT':
            cancel_condition = f"Закрытие цены выше ${cancel_level:.6f} (пробой сопротивления)"
        else:
            cancel_condition = "Нет активного сигнала"

        reasoning = []
        if abs(tech_score) > 0.2: reasoning.append(f"тех={tech_score:+.2f}")
        if abs(news_score) > 0.2: reasoning.append(f"новости={sentiment}")
        if ai_score != 0: reasoning.append(f"AI={ai_score:+.2f}")
        if opinion_score != 0: reasoning.append(f"мнения={opinion_score:+.2f}")
        reasoning.append(f"RSI={rsi:.0f}")
        reasoning.append(f"Stoch={stoch_k:.0f}")
        if ema_cross in ['bullish', 'bearish']:
            reasoning.append(f"EMA-cross={ema_cross}")
        if contradiction: reasoning.append("ПРОТИВОРЕЧИЕ")
        if opinion_conflict: reasoning.append("МНЕНИЯ vs ТЕХНИКА")

        return {
            'topic': topic, 'topic_ru': topic_ru, 'action': action, 'action_ru': action_ru,
            'confidence': confidence, 'sentiment': sentiment, 'sentiment_score': sentiment_score,
            'news_count': news_count, 'reasoning': ', '.join(reasoning),
            'reasoning_details': reasoning_details,
            'risk_factors': risk_factors,
            'cancel_condition': cancel_condition,
            'signal_validity': signal_validity,
            'summary': f"Анализ {news_count} новостей + теханализ + AI + мнения. Тренд: {trend}, RSI: {rsi:.0f}",
            'price': price, 'key_factors': sentiment_data.get('key_factors', []),
            'ai_news_data': ai_news_data or {},
            'opinion_data': opinion_data or {},
            'opinion_conflict': opinion_conflict,
            'prediction': {
                'direction_ru': dir_ru, 'expected_move_pct': round(abs(exp_move), 2),
                'target_realistic': round(tp3, 6), 'horizon': horizon,
            },
            'risk_level': risk_lvl,
            'stop_loss': round(sl, 6), 'take_profit': round(tp3, 6),
            'entry_ideal': round(entry_ideal, 6),
            'entry_zone_low': round(entry_zone_low, 6),
            'entry_zone_high': round(entry_zone_high, 6),
            'take_profit_1': round(tp1, 6),
            'take_profit_2': round(tp2, 6),
            'take_profit_3': round(tp3, 6),
            'tp1_partial': float(os.getenv('TAKE_PROFIT_PARTIAL_1', '0.5')),
            'tp2_partial': float(os.getenv('TAKE_PROFIT_PARTIAL_2', '0.3')),
            'tp3_partial': float(os.getenv('TAKE_PROFIT_PARTIAL_3', '0.2')),
            'cancel_level': round(cancel_level, 6),
            'support_levels': support_levels,
            'resistance_levels': resistance_levels,
            'entry_price': round(entry_ideal, 6),
            'position_size_pct': round(size_pct, 2),
            'technical': technical
        }


# ============================================================================
# DAILY OUTLOOK ANALYZER
# ============================================================================
class DailyOutlookAnalyzer:
    def __init__(self, topics: Dict[str, str]):
        self.topics = topics
        self.timezone_offset = int(os.getenv('TIMEZONE_OFFSET', '3'))
        self.briefing_hour = int(os.getenv('MORNING_BRIEFING_HOUR', '8'))

    def is_briefing_time(self, last_briefing_date: Optional[str]) -> bool:
        now = datetime.utcnow() + timedelta(hours=self.timezone_offset)
        current_hour = now.hour
        today = now.strftime('%Y-%m-%d')

        if current_hour == self.briefing_hour and last_briefing_date != today:
            return True
        if last_briefing_date != today and current_hour > self.briefing_hour and current_hour < self.briefing_hour + 4:
            return True
        return False

    async def analyze_daily_outlook(self, signals: Dict[str, Dict],
                                     technical_data: Dict[str, Dict]) -> Dict:
        outlooks = []

        for topic, topic_ru in self.topics.items():
            if topic not in signals or topic not in technical_data:
                continue

            signal = signals[topic]
            tech = technical_data[topic]
            trend_strength = self._calculate_trend_strength(signal, tech)

            outlooks.append({
                'topic': topic,
                'topic_ru': topic_ru,
                'action': signal['action'],
                'confidence': signal['confidence'],
                'price': signal['price'],
                'rsi': tech.get('rsi', 50),
                'stochastic_k': tech.get('stochastic_k', 50),
                'ema_cross': tech.get('ema_cross', 'none'),
                'trend': tech.get('trend', 'unknown'),
                'trend_strength': trend_strength,
                'sentiment': signal.get('sentiment', 'neutral'),
                'news_count': signal.get('news_count', 0),
                'stop_loss': signal.get('stop_loss', 0),
                'take_profit': signal.get('take_profit', 0),
                'ai_summary': signal.get('ai_news_data', {}).get('ai_summary', ''),
                'opinion_consensus': signal.get('opinion_data', {}).get('consensus', 'neutral'),
            })

        if not outlooks:
            return {'ready': False, 'reason': 'Нет данных для анализа'}

        long_candidates = [o for o in outlooks if o['action'] == 'LONG']
        short_candidates = [o for o in outlooks if o['action'] == 'SHORT']
        long_candidates.sort(key=lambda x: x['trend_strength'], reverse=True)
        short_candidates.sort(key=lambda x: x['trend_strength'], reverse=True)

        best_long = long_candidates[0] if long_candidates else None
        best_short = short_candidates[0] if short_candidates else None

        if not best_long:
            oversold = [o for o in outlooks if o['rsi'] < 40]
            if oversold:
                best_long = max(oversold, key=lambda x: 100 - x['rsi'])
                best_long['reason'] = 'Технически перепродан (низкий RSI)'

        if not best_short:
            overbought = [o for o in outlooks if o['rsi'] > 60]
            if overbought:
                best_short = max(overbought, key=lambda x: x['rsi'])
                best_short['reason'] = 'Технически перекуплен (высокий RSI)'

        return {
            'ready': True,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'outlooks': outlooks,
            'best_long': best_long,
            'best_short': best_short,
            'long_candidates_count': len(long_candidates),
            'short_candidates_count': len(short_candidates),
        }

    def _calculate_trend_strength(self, signal: Dict, tech: Dict) -> float:
        score = 0.0
        confidence = signal.get('confidence', 0)
        score += (confidence - 50) * 0.8

        rsi = tech.get('rsi', 50)
        if signal['action'] == 'LONG':
            if rsi < 30: score += 25
            elif rsi < 40: score += 15
            elif rsi < 50: score += 5
            elif rsi > 70: score -= 20
        elif signal['action'] == 'SHORT':
            if rsi > 70: score += 25
            elif rsi > 60: score += 15
            elif rsi > 50: score += 5
            elif rsi < 30: score -= 20

        stoch_k = tech.get('stochastic_k', 50)
        if signal['action'] == 'LONG' and stoch_k < 30:
            score += 10
        elif signal['action'] == 'SHORT' and stoch_k > 70:
            score += 10

        ema_cross = tech.get('ema_cross', 'none')
        if signal['action'] == 'LONG' and ema_cross == 'bullish':
            score += 15
        elif signal['action'] == 'SHORT' and ema_cross == 'bearish':
            score += 15

        sentiment = signal.get('sentiment', 'neutral')
        if sentiment == 'positive': score += 15
        elif sentiment == 'negative': score -= 15

        news_count = signal.get('news_count', 0)
        score += min(news_count * 1.5, 15)

        trend = tech.get('trend', '')
        if 'bullish' in trend:
            score += 20 if signal['action'] == 'LONG' else -10
        elif 'bearish' in trend:
            score += 20 if signal['action'] == 'SHORT' else -10

        return max(-100, min(100, score))


# ============================================================================
# MARKET OVERVIEW ANALYZER
# ============================================================================
class MarketOverviewAnalyzer:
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

    def __init__(self, price_provider: PriceProvider, news: NewsAggregator, ai: OllamaAnalyzer):
        self.price_provider = price_provider
        self.news = news
        self.ai = ai
        self.enabled = os.getenv('ANALYZE_STOCK_MARKET', 'true').lower() == 'true'

    async def analyze_market_overview(self, session: ClientSession) -> Dict:
        if not self.enabled:
            return {'available': False, 'reason': 'Отключен в .env'}

        overview = {
            'available': True,
            'indices': {},
            'market_sentiment': 'neutral',
            'sentiment_score': 50,
            'ai_analysis': '',
            'bullish_signals': [],
            'bearish_signals': [],
            'key_events': [],
            'risk_level': 'СРЕДНИЙ 🟡',
            'news_count': 0,
        }

        logger.info("📈 Получаю индексы фондового рынка...")
        indices_tasks = [
            self.price_provider.get_index_data(key, session)
            for key in self.INDEX_NAMES.keys()
        ]
        indices_results = await asyncio.gather(*indices_tasks, return_exceptions=True)

        for key, result in zip(self.INDEX_NAMES.keys(), indices_results):
            if isinstance(result, Exception) or not result.get('available'):
                continue
            result['display_name'] = self.INDEX_NAMES[key]
            overview['indices'][key] = result

        overview['market_direction'] = self._analyze_indices(overview['indices'])

        logger.info("📰 Собираю новости фондового рынка...")
        news_list = await self.news.fetch_news('stock_market')
        overview['news_count'] = len(news_list)

        if self.ai.enabled and news_list:
            logger.info("🤖 AI анализ фондового рынка...")
            ai_result = await self._ai_market_analysis(news_list, overview['indices'])
            if ai_result:
                overview['ai_analysis'] = ai_result.get('summary', '')
                overview['market_sentiment'] = ai_result.get('sentiment', 'neutral')
                overview['sentiment_score'] = ai_result.get('score', 50)
                overview['bullish_signals'] = ai_result.get('bullish_signals', [])
                overview['bearish_signals'] = ai_result.get('bearish_signals', [])
                overview['key_events'] = ai_result.get('key_events', [])

        vix_data = overview['indices'].get('vix', {})
        if vix_data.get('available'):
            vix_value = vix_data.get('current', 20)
            if vix_value < 15:
                overview['risk_level'] = 'НИЗКИЙ 🟢'
            elif vix_value < 25:
                overview['risk_level'] = 'СРЕДНИЙ 🟡'
            elif vix_value < 35:
                overview['risk_level'] = 'ВЫСОКИЙ 🔴'
            else:
                overview['risk_level'] = 'ЭКСТРЕМАЛЬНЫЙ 💀'

        logger.info(f"📈 Фондовый рынок: {len(overview['indices'])} индексов, "
                   f"{overview['news_count']} новостей, "
                   f"сентимент: {overview['market_sentiment']}")

        return overview

    def _analyze_indices(self, indices: Dict) -> str:
        changes = []
        for key, data in indices.items():
            if key == 'vix':
                continue
            if data.get('available'):
                changes.append(data.get('change_pct', 0))

        if not changes:
            return 'unknown'

        avg_change = sum(changes) / len(changes)

        if avg_change > 0.5:
            return 'strong_bullish'
        elif avg_change > 0.1:
            return 'bullish'
        elif avg_change < -0.5:
            return 'strong_bearish'
        elif avg_change < -0.1:
            return 'bearish'
        return 'neutral'

    async def _ai_market_analysis(self, news_list: List[Dict], indices: Dict) -> Optional[Dict]:
        news_text = "\n".join([
            f"- {n['title'][:80]}"
            for n in news_list[:10]
        ])

        indices_text = []
        for key, data in indices.items():
            if data.get('available') and key != 'vix':
                arrow = "📈" if data.get('change_pct', 0) > 0 else "📉"
                indices_text.append(
                    f"{arrow} {self.INDEX_NAMES.get(key, key)}: {data.get('current', 0):.0f} "
                    f"({data.get('change_pct', 0):+.2f}%)"
                )

        indices_summary = "\n".join(indices_text) if indices_text else "Нет данных по индексам"

        prompt = f"""Ты аналитик фондового рынка. Проанализируй состояние рынка.

ИНДЕКСЫ СЕГОДНЯ:
{indices_summary}

ПОСЛЕДНИЕ НОВОСТИ:
{news_text}

Ответь СТРОГО в этом формате:

SUMMARY: 1-2 предложения об общем состоянии рынка
SENTIMENT: bullish/bearish/neutral
SCORE: число от 0 до 100 (50 = нейтрально)
BULLISH_SIGNALS: сигнал роста 1; сигнал роста 2; сигнал роста 3
BEARISH_SIGNALS: сигнал падения 1; сигнал падения 2
KEY_EVENTS: важное событие 1; важное событие 2

Не добавляй пояснений. Только эти 6 строк."""

        response = await self.ai._call_model(prompt, max_tokens=350)
        if not response:
            return None

        result = {
            'summary': '',
            'sentiment': 'neutral',
            'score': 50,
            'bullish_signals': [],
            'bearish_signals': [],
            'key_events': []
        }

        text = response.strip()
        text = re.sub(r'```[a-z]*\n?', '', text)
        text = re.sub(r'```', '', text)

        lines = [l.strip() for l in text.split('\n') if l.strip()]

        for line in lines:
            line_upper = line.upper()

            if line_upper.startswith('SUMMARY:'):
                result['summary'] = line.split(':', 1)[1].strip()[:300]
            elif line_upper.startswith('SENTIMENT:'):
                sent = line.split(':', 1)[1].strip().lower()
                if 'bull' in sent:
                    result['sentiment'] = 'bullish'
                elif 'bear' in sent:
                    result['sentiment'] = 'bearish'
                else:
                    result['sentiment'] = 'neutral'
            elif line_upper.startswith('SCORE:'):
                match = re.search(r'(\d+)', line)
                if match:
                    result['score'] = int(match.group(1))
            elif line_upper.startswith('BULLISH_SIGNALS:'):
                signals_text = line.split(':', 1)[1].strip()
                result['bullish_signals'] = [s.strip() for s in signals_text.split(';') if s.strip()][:3]
            elif line_upper.startswith('BEARISH_SIGNALS:'):
                signals_text = line.split(':', 1)[1].strip()
                result['bearish_signals'] = [s.strip() for s in signals_text.split(';') if s.strip()][:3]
            elif line_upper.startswith('KEY_EVENTS:'):
                events_text = line.split(':', 1)[1].strip()
                result['key_events'] = [e.strip() for e in events_text.split(';') if e.strip()][:2]

        return result


# ============================================================================
# NOTIFICATION MANAGER
# ============================================================================
class NotificationManager:
    def __init__(self):
        self.timezone_offset = int(os.getenv('TIMEZONE_OFFSET', '3'))
        self.urgent_confidence = int(os.getenv('URGENT_SIGNAL_CONFIDENCE', '80'))
        self.quiet_start = int(os.getenv('QUIET_HOURS_START', '23'))
        self.quiet_end = int(os.getenv('QUIET_HOURS_END', '7'))
        self.morning_hour = int(os.getenv('MORNING_BRIEFING_HOUR', '8'))
        self.evening_hour = int(os.getenv('EVENING_SUMMARY_HOUR', '20'))

        self.last_signals = {}
        self.last_briefing_date = None
        self.last_summary_date = None

    def get_current_hour(self) -> int:
        return (datetime.utcnow() + timedelta(hours=self.timezone_offset)).hour

    def get_today(self) -> str:
        return (datetime.utcnow() + timedelta(hours=self.timezone_offset)).strftime('%Y-%m-%d')

    def is_quiet_hours(self) -> bool:
        hour = self.get_current_hour()
        if self.quiet_start > self.quiet_end:
            return hour >= self.quiet_start or hour < self.quiet_end
        else:
            return self.quiet_start <= hour < self.quiet_end

    def should_send_morning_briefing(self) -> bool:
        today = self.get_today()
        hour = self.get_current_hour()

        if self.last_briefing_date == today:
            return False

        if self.morning_hour <= hour < self.morning_hour + 2:
            return True

        return False

    def should_send_evening_summary(self) -> bool:
        today = self.get_today()
        hour = self.get_current_hour()

        if self.last_summary_date == today:
            return False

        if self.evening_hour <= hour < self.evening_hour + 2:
            return True

        return False

    def mark_briefing_sent(self):
        self.last_briefing_date = self.get_today()

    def mark_summary_sent(self):
        self.last_summary_date = self.get_today()

    def should_send_urgent_signal(self, topic: str, signal: Dict) -> bool:
        if self.is_quiet_hours():
            return False

        if signal['confidence'] < self.urgent_confidence:
            return False

        if signal['action'] == 'HOLD':
            return False

        last = self.last_signals.get(topic)
        if last:
            if last['action'] == signal['action']:
                if signal['confidence'] - last['confidence'] < 10:
                    return False

            time_diff = (datetime.now() - last['timestamp']).total_seconds() / 3600
            if time_diff < 4:
                return False

        return True

    def is_signal_changed(self, topic: str, signal: Dict) -> bool:
        last = self.last_signals.get(topic)
        if not last:
            return signal['action'] != 'HOLD'

        if last['action'] in ['LONG', 'SHORT'] and signal['action'] in ['LONG', 'SHORT']:
            if last['action'] != signal['action']:
                return True

        return False

    def update_signal_history(self, topic: str, signal: Dict):
        self.last_signals[topic] = {
            'action': signal['action'],
            'confidence': signal['confidence'],
            'timestamp': datetime.now(),
            'price': signal.get('price', 0),
        }

    def get_signal_changes_summary(self) -> List[Dict]:
        changes = []
        for topic, current in self.last_signals.items():
            age_hours = (datetime.now() - current['timestamp']).total_seconds() / 3600
            if age_hours < 24:
                changes.append({
                    'topic': topic,
                    'action': current['action'],
                    'confidence': current['confidence'],
                    'age_hours': round(age_hours, 1),
                })
        return changes


# ============================================================================
# NTFY NOTIFIER (с защитой от двойного топика в URL)
# ============================================================================
class NtfyNotifier:
    def __init__(self):
        base_url = os.getenv('NTFY_URL', 'http://rpg_ntfy:80').rstrip('/')
        topic_out = os.getenv('NTFY_TOPIC_OUT', 'trading_signals')

        # Убираем topic_out из base_url если он там случайно оказался
        if base_url.endswith(f'/{topic_out}'):
            base_url = base_url[:-len(topic_out)-1]

        self.ntfy_url = base_url
        self.topic_out = topic_out
        self.enabled = os.getenv('NTFY_ENABLED', 'true').lower() == 'true'
        self.db = DatabaseManager()
        self.last_signal_hash = {}

        self.send_url = f"{self.ntfy_url}/{self.topic_out}"

        if self.enabled:
            logger.info(f"📢 Ntfy base URL: {self.ntfy_url}")
            logger.info(f"📢 Ntfy send URL: {self.send_url}")

    def _hash(self, topic: str, signal: Dict) -> str:
        key = f"{topic}_{signal['action']}_{signal['confidence']}_{int(signal.get('price', 0) * 10000)}"
        return hashlib.md5(key.encode()).hexdigest()

    def send_notification(self, title: str, message: str, priority: int = 3, tags: List[str] = None):
        if not self.enabled:
            return False
        clean_title = re.sub(r'[^\x00-\x7F]+', '', title).strip() or "Signal"
        headers = {'Title': clean_title, 'Priority': str(priority)}
        if tags:
            headers['Tags'] = ','.join([re.sub(r'[^\x00-\x7F]+', '', t) for t in tags])
        try:
            resp = requests.post(self.send_url, data=message.encode('utf-8'),
                                headers=headers, timeout=10)
            if resp.status_code == 200:
                logger.info(f"📢 Уведомление: {title[:60]}")
                return True
            logger.warning(f"📢 Ntfy HTTP {resp.status_code}: {resp.text[:100] if resp.text else ''}")
            return False
        except Exception as e:
            logger.error(f"❌ Ntfy error: {e}")
            return False

    def send_signal_notification(self, topic: str, signal: Dict, price: float,
                                 prediction: Dict = None, ai_analysis: str = None,
                                 ai_news_data: Dict = None, key_factors: List[str] = None,
                                 is_urgent: bool = False):
        if not self.enabled:
            return
        signal_hash = self._hash(topic, signal)
        if self.db.is_notification_sent(topic, signal_hash):
            return

        emoji = "🟢" if signal['action'] == 'LONG' else "🔴" if signal['action'] == 'SHORT' else "⚪"
        urgent_emoji = "🚨 " if is_urgent else ""
        priority = 5 if is_urgent else 4 if signal['confidence'] > 75 else 3

        if signal['topic'] in ['usdt', 'usdc']:
            currency = "₽"
        else:
            currency = "$"

        if price < 1:
            price_format = f"{price:.6f}"
        else:
            price_format = f"{price:.2f}"

        title = f"{urgent_emoji}💹 {topic.upper()} - {signal['action']} ({signal['confidence']}%)"

        msg = f"{emoji} {signal['action_ru']} | {topic.upper()}\n"
        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        msg += f"📊 Уверенность: {signal['confidence']}% | Риск: {signal['risk_level']['emoji']} {signal['risk_level']['level']}\n"
        msg += f"💰 Текущая цена: {currency}{price_format}\n"
        msg += f"⏰ Актуальность: {signal.get('signal_validity', '3-5 дней')}\n"

        msg += f"\n💼 ТОРГОВЫЙ ПЛАН:\n"
        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        entry_zone_low = signal.get('entry_zone_low', price)
        entry_zone_high = signal.get('entry_zone_high', price)
        entry_ideal = signal.get('entry_ideal', price)

        msg += f"📍 ЗОНА ВХОДА:\n"
        msg += f"   {currency}{entry_zone_low:.6f} — {currency}{entry_zone_high:.6f}\n"
        msg += f"   🎯 Идеальная точка: {currency}{entry_ideal:.6f}\n"

        sl = signal.get('stop_loss', 0)
        sl_pct = abs(sl - entry_ideal) / entry_ideal * 100 if entry_ideal > 0 else 0
        msg += f"\n🛑 СТОП-ЛОСС:\n"
        msg += f"   {currency}{sl:.6f} (-{sl_pct:.1f}%)\n"

        tp1 = signal.get('take_profit_1', 0)
        tp2 = signal.get('take_profit_2', 0)
        tp3 = signal.get('take_profit_3', 0)
        tp1_pct = (tp1 - entry_ideal) / entry_ideal * 100 if entry_ideal > 0 else 0
        tp2_pct = (tp2 - entry_ideal) / entry_ideal * 100 if entry_ideal > 0 else 0
        tp3_pct = (tp3 - entry_ideal) / entry_ideal * 100 if entry_ideal > 0 else 0

        if signal['action'] == 'SHORT':
            tp1_pct = abs(tp1_pct)
            tp2_pct = abs(tp2_pct)
            tp3_pct = abs(tp3_pct)

        tp1_partial = int(signal.get('tp1_partial', 0.5) * 100)
        tp2_partial = int(signal.get('tp2_partial', 0.3) * 100)
        tp3_partial = int(signal.get('tp3_partial', 0.2) * 100)

        msg += f"\n🎯 ТЕЙК-ПРОФИТЫ:\n"
        msg += f"   TP1: {currency}{tp1:.6f} (+{tp1_pct:.1f}%) — фиксация {tp1_partial}%\n"
        msg += f"   TP2: {currency}{tp2:.6f} (+{tp2_pct:.1f}%) — фиксация {tp2_partial}%\n"
        msg += f"   TP3: {currency}{tp3:.6f} (+{tp3_pct:.1f}%) — фиксация {tp3_partial}%\n"

        msg += f"\n📏 Размер позиции: {signal['position_size_pct']:.1f}% баланса (риск 2%)\n"

        msg += f"\n⚠️ ОТМЕНА СИГНАЛА:\n"
        msg += f"   {signal.get('cancel_condition', 'Не указано')}\n"

        msg += f"\n📈 ТЕХНИЧЕСКИЙ АНАЛИЗ:\n"
        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        tech = signal['technical']
        msg += f"   RSI(14): {tech.get('rsi', 0):.1f}"
        if tech.get('rsi', 50) > 70:
            msg += " (перекуплен)"
        elif tech.get('rsi', 50) < 30:
            msg += " (перепродан)"
        msg += "\n"

        msg += f"   Stochastic: %K={tech.get('stochastic_k', 50):.1f} %D={tech.get('stochastic_d', 50):.1f}\n"

        ema_cross = tech.get('ema_cross', 'none')
        if ema_cross == 'bullish':
            msg += f"   EMA Cross: 📈 БЫЧЬЕ пересечение!\n"
        elif ema_cross == 'bearish':
            msg += f"   EMA Cross: 📉 МЕДВЕЖЬЕ пересечение!\n"
        elif ema_cross == 'bullish_trend':
            msg += f"   EMA Cross: бычий тренд\n"
        elif ema_cross == 'bearish_trend':
            msg += f"   EMA Cross: медвежий тренд\n"

        msg += f"   Тренд: {tech.get('trend', 'unknown')}\n"
        msg += f"   ATR(14): {tech.get('atr', 0):.6f} (волатильность)\n"

        support = signal.get('support_levels', [])
        resistance = signal.get('resistance_levels', [])
        if support or resistance:
            msg += f"\n📊 КЛЮЧЕВЫЕ УРОВНИ:\n"
            if resistance:
                msg += f"   Сопротивление: {', '.join([f'{currency}{r:.6f}' for r in resistance[:2]])}\n"
            if support:
                msg += f"   Поддержка: {', '.join([f'{currency}{s:.6f}' for s in support[:2]])}\n"

        reasoning_details = signal.get('reasoning_details', [])
        if reasoning_details:
            msg += f"\n💡 ПОЧЕМУ ЭТОТ СИГНАЛ:\n"
            for detail in reasoning_details[:4]:
                msg += f"   • {detail}\n"

        if signal.get('news_count', 0) > 0:
            msg += f"\n📰 НОВОСТНОЙ ФОН:\n"
            msg += f"   Сентимент: {signal.get('sentiment', 'neutral')} "
            msg += f"({signal.get('sentiment_score', 0.5):.2f})\n"
            msg += f"   Новостей: {signal.get('news_count', 0)}\n"

            if key_factors:
                for f in key_factors[:3]:
                    msg += f"   • {f[:80]}\n"

        if ai_news_data and ai_news_data.get('ai_available'):
            msg += f"\n🤖 AI АНАЛИЗ:\n"
            if ai_news_data.get('ai_summary'):
                msg += f"   📝 {ai_news_data['ai_summary']}\n"
            if ai_news_data.get('key_drivers'):
                for d in ai_news_data['key_drivers'][:2]:
                    msg += f"   🔑 {d[:80]}\n"

        if ai_analysis:
            msg += f"\n🧠 AI КОММЕНТАРИЙ:\n"
            for line in ai_analysis.split('\n')[:4]:
                if line.strip():
                    msg += f"   {line.strip()}\n"

        opinion_data = signal.get('opinion_data', {})
        if opinion_data.get('available'):
            msg += f"\n👥 МНЕНИЯ СООБЩЕСТВА:\n"
            bull_pct = opinion_data.get('bullish_pct', 50)
            bear_pct = opinion_data.get('bearish_pct', 50)
            msg += f"   🟢 Бычьи: {bull_pct}% | 🔴 Медвежьи: {bear_pct}%\n"
            if opinion_data.get('top_bull_arg'):
                msg += f"   📈 За: {opinion_data['top_bull_arg'][:100]}\n"
            if opinion_data.get('top_bear_arg'):
                msg += f"   📉 Против: {opinion_data['top_bear_arg'][:100]}\n"

        risk_factors = signal.get('risk_factors', [])
        if risk_factors:
            msg += f"\n⚠️ РИСКИ И ПРЕДУПРЕЖДЕНИЯ:\n"
            for risk in risk_factors[:3]:
                msg += f"   ⚠️ {risk}\n"

        rr = 0
        if signal['action'] == 'LONG' and entry_ideal > sl:
            rr = (tp3 - entry_ideal) / (entry_ideal - sl)
        elif signal['action'] == 'SHORT' and sl > entry_ideal:
            rr = (entry_ideal - tp3) / (sl - entry_ideal)

        msg += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        msg += f"📊 Risk/Reward: 1:{rr:.1f} | Прогноз: {prediction.get('expected_move_pct', 0):.1f}% за {prediction.get('horizon', '?')}\n"

        if is_urgent:
            msg += f"\n🚨 СРОЧНЫЙ СИГНАЛ: Высокая уверенность ({signal['confidence']}%)\n"

        tags = ['chart', 'robot']
        if is_urgent:
            tags.append('rotating_light')

        if self.send_notification(title, msg, priority, tags):
            self.db.save_notification(topic, signal_hash)

    def send_market_summary(self, signals: Dict, balance: float, positions: Dict, ai_stats: Dict = None):
        if not self.enabled:
            return
        title = f"📊 Сводка - {datetime.now().strftime('%H:%M')}"
        msg = f"🤖 ОБЗОР РЫНКА\n━━━━━━━━━━━━━━━━━━\n"
        msg += f"💰 Баланс: ${balance:.2f} | Позиций: {len(positions)}\n\n"
        for t, s in signals.items():
            e = "🟢" if s['action'] == 'LONG' else "🔴" if s['action'] == 'SHORT' else "⚪"
            msg += f"{e} {t}: {s['action']} ({s['confidence']}%) RSI:{s['technical'].get('rsi',0):.0f}\n"

        if ai_stats and ai_stats.get('calls', 0) > 0:
            msg += f"\n🤖 AI статистика:\n"
            msg += f"   Запросов: {ai_stats['calls']} (OK: {ai_stats['success']})\n"
            msg += f"   Успешность: {ai_stats['success_rate']}%\n"
            msg += f"   Среднее время: {ai_stats['avg_response_time']}s\n"

        stats = self.db.get_stats()
        if stats:
            msg += f"\n📈 Сигналов: {stats.get('total_signals', 0)}\n"
            msg += f"💼 Сделок: {stats.get('total_trades', 0)}\n"
            msg += f"🎯 Win Rate: {stats.get('win_rate', 0):.1f}%\n"
            msg += f"💰 PnL: ${stats.get('total_pnl', 0):.2f}\n"
        self.send_notification(title, msg, 1, ['bar_chart'])

    def send_morning_briefing(self, outlook: Dict, ai_comment: str = None):
        if not self.enabled or not outlook.get('ready'):
            return

        date_str = outlook.get('date', '')
        title = f"☀️ УТРЕННИЙ БРИФИНГ - {date_str}"

        msg = f"🌅 ДОБРОЕ УТРО! ПЛАН НА ДЕНЬ\n"
        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        msg += f"📅 {datetime.now().strftime('%A, %d %B %Y')}\n"
        msg += f"⏰ Время: {datetime.now().strftime('%H:%M')} МСК\n"
        msg += f"💡 Команды ассистенту: /помощь в топик trading_in\n\n"

        market = outlook.get('market_overview', {})
        if market and market.get('available'):
            msg += f"📈 ФОНДОВЫЙ РЫНОК:\n"
            msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

            indices = market.get('indices', {})
            for key, data in indices.items():
                if not data.get('available'):
                    continue
                arrow = "📈" if data.get('change_pct', 0) > 0 else "📉" if data.get('change_pct', 0) < 0 else "➡️"
                name = data.get('display_name', key)
                current = data.get('current', 0)
                change = data.get('change_pct', 0)
                msg += f"{arrow} {name:<18} {current:>10,.0f} ({change:+.2f}%)\n"

            sentiment = market.get('market_sentiment', 'neutral')
            score = market.get('sentiment_score', 50)
            sentiment_emoji = "🟢" if sentiment == 'bullish' else "🔴" if sentiment == 'bearish' else "🟡"
            msg += f"\n{sentiment_emoji} Настроение: {sentiment.upper()} ({score}/100)\n"

            if market.get('ai_analysis'):
                msg += f"\n🤖 AI АНАЛИЗ РЫНКА:\n"
                msg += f"   {market['ai_analysis']}\n"

            bullish_signals = market.get('bullish_signals', [])
            if bullish_signals:
                msg += f"\n🟢 СИГНАЛЫ РОСТА:\n"
                for s in bullish_signals[:3]:
                    msg += f"  📈 {s}\n"

            bearish_signals = market.get('bearish_signals', [])
            if bearish_signals:
                msg += f"\n🔴 СИГНАЛЫ ПАДЕНИЯ:\n"
                for s in bearish_signals[:3]:
                    msg += f"  📉 {s}\n"

            msg += f"\n⚠️ Уровень риска: {market.get('risk_level', 'СРЕДНИЙ 🟡')}\n"
            msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

        opinions = outlook.get('opinions_overview', {})
        if opinions and opinions.get('topics_analyzed', 0) > 0:
            msg += f"👥 МНЕНИЯ АНАЛИТИКОВ И ИНВЕСТОРОВ:\n"
            msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            msg += f"📊 Проанализировано: {opinions.get('total_opinions', 0)} мнений "
            msg += f"по {opinions.get('topics_analyzed', 0)} активам\n"

            bullish_topics = opinions.get('bullish_topics', [])
            if bullish_topics:
                msg += f"\n🟢 БЫЧЬИЙ КОНСЕНСУС:\n"
                for item in bullish_topics[:3]:
                    msg += f"  📈 {item['topic'].upper()}: {item['bullish_pct']}% за\n"

            bearish_topics = opinions.get('bearish_topics', [])
            if bearish_topics:
                msg += f"\n🔴 МЕДВЕЖЬИЙ КОНСЕНСУС:\n"
                for item in bearish_topics[:3]:
                    msg += f"  📉 {item['topic'].upper()}: {item['bearish_pct']}% против\n"

            overall = opinions.get('overall_sentiment', 'neutral')
            overall_emoji = "🟢" if overall == 'bullish' else "🔴" if overall == 'bearish' else "🟡"
            msg += f"\n{overall_emoji} Общий настрой сообщества: {overall.upper()}\n"
            msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

        msg += f"🎯 ГЛАВНЫЕ РЕКОМЕНДАЦИИ ДНЯ:\n"

        best_long = outlook.get('best_long')
        best_short = outlook.get('best_short')

        if best_long:
            currency = "₽" if best_long['topic'] in ['usdt', 'usdc'] else "$"
            price_fmt = f"{best_long['price']:.6f}" if best_long['price'] < 1 else f"{best_long['price']:.2f}"
            msg += f"\n🟢 ЛУЧШИЙ ДЛЯ ПОКУПКИ: {best_long['topic_ru'].upper()}\n"
            msg += f"   💰 Цена: {currency}{price_fmt}\n"
            msg += f"   📊 Уверенность: {best_long['confidence']}%\n"
            msg += f"   📈 RSI: {best_long['rsi']:.0f} | Stoch: {best_long.get('stochastic_k', 50):.0f}\n"
            msg += f"   🎯 Цель: {currency}{best_long['take_profit']:.6f}\n"
            msg += f"   🛑 Стоп: {currency}{best_long['stop_loss']:.6f}\n"
            if best_long.get('reason'):
                msg += f"   💡 {best_long['reason']}\n"
            if best_long.get('ai_summary'):
                msg += f"   🤖 {best_long['ai_summary'][:150]}...\n"
            if best_long.get('opinion_consensus') and best_long['opinion_consensus'] != 'neutral':
                msg += f"   👥 Консенсус: {best_long['opinion_consensus']}\n"
            if best_long.get('ema_cross') in ['bullish', 'bearish']:
                msg += f"   📊 EMA Cross: {best_long['ema_cross']}\n"
        else:
            msg += f"\n⚪ Нет явных возможностей для LONG\n"

        if best_short:
            currency = "₽" if best_short['topic'] in ['usdt', 'usdc'] else "$"
            price_fmt = f"{best_short['price']:.6f}" if best_short['price'] < 1 else f"{best_short['price']:.2f}"
            msg += f"\n🔴 ЛУЧШИЙ ДЛЯ ПРОДАЖИ: {best_short['topic_ru'].upper()}\n"
            msg += f"   💰 Цена: {currency}{price_fmt}\n"
            msg += f"   📊 Уверенность: {best_short['confidence']}%\n"
            msg += f"   📈 RSI: {best_short['rsi']:.0f} | Stoch: {best_short.get('stochastic_k', 50):.0f}\n"
            msg += f"   🎯 Цель: {currency}{best_short['take_profit']:.6f}\n"
            msg += f"   🛑 Стоп: {currency}{best_short['stop_loss']:.6f}\n"
            if best_short.get('reason'):
                msg += f"   💡 {best_short['reason']}\n"
            if best_short.get('ai_summary'):
                msg += f"   🤖 {best_short['ai_summary'][:150]}...\n"
        else:
            msg += f"\n⚪ Нет явных возможностей для SHORT\n"

        if ai_comment:
            msg += f"\n🤖 AI ПРОГНОЗ НА ДЕНЬ:\n"
            for line in ai_comment.split('\n')[:5]:
                if line.strip():
                    msg += f"   {line.strip()}\n"

        msg += f"\n📊 ОБЗОР АКТИВОВ:\n"
        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        outlooks_sorted = sorted(outlook.get('outlooks', []),
                                key=lambda x: x.get('trend_strength', 0), reverse=True)

        for o in outlooks_sorted:
            emoji = "🟢" if o['action'] == 'LONG' else "🔴" if o['action'] == 'SHORT' else "⚪"
            strength = o.get('trend_strength', 0)
            strength_bar = "█" * int(abs(strength) / 10) + "░" * (10 - int(abs(strength) / 10))

            currency = "₽" if o['topic'] in ['usdt', 'usdc'] else "$"
            price_fmt = f"{o['price']:.6f}" if o['price'] < 1 else f"{o['price']:,.2f}"
            msg += f"{emoji} {o['topic_ru'][:22]:<22} {o['action']:<6} ({o['confidence']}%)\n"
            msg += f"   💰 {currency}{price_fmt} | RSI: {o['rsi']:.0f} | Stoch: {o.get('stochastic_k', 50):.0f} | Сила: {strength_bar} {strength:+.0f}\n"

        msg += f"\n📈 СТАТИСТИКА ДНЯ:\n"
        msg += f"   🟢 LONG: {outlook.get('long_candidates_count', 0)}\n"
        msg += f"   🔴 SHORT: {outlook.get('short_candidates_count', 0)}\n"
        total = len(outlook.get('outlooks', []))
        msg += f"   ⚪ HOLD: {total - outlook.get('long_candidates_count', 0) - outlook.get('short_candidates_count', 0)}\n"

        msg += f"\n⚠️ Это анализ, а не финансовая рекомендация.\n"
        msg += f"Управляйте рисками и используйте стоп-лоссы!\n"

        self.send_notification(title, msg, priority=5, tags=['sunrise', 'calendar', 'bar_chart'])


# ============================================================================
# AI ASSISTANT
# ============================================================================
class AIAssistant:
    """Интерактивный ИИ-ассистент для обработки команд из Ntfy"""

    HELP_TEXT = """🤖 Я ИИ-аналитик! Вот что я умею:

📊 АНАЛИТИКА:
/анализ <актив> — детальный анализ актива
/цены — текущие цены всех активов
/новости <актив> — последние новости
/сигналы — активные торговые сигналы

🎯 СОВЕТЫ:
/совет — общий совет по рынку
/портфель — состояние портфеля
/лучшее — лучший актив для покупки сейчас

⚙️ УПРАВЛЕНИЕ:
/мониторинг — список отслеживаемых активов
/добавить <тикер> — добавить актив на мониторинг
/удалить <тикер> — убрать с мониторинга
/пауза — приостановить уведомления
/старт — возобновить уведомления

❓ ОБЩЕЕ:
/помощь — это сообщение
/статус — состояние бота

Примеры:
/анализ bitcoin
/добавить pepe
/совет"""

    def __init__(self, ollama: OllamaAnalyzer, db: DatabaseManager):
        self.ollama = ollama
        self.db = db
        self.bot = None
        self.language = os.getenv('AI_ASSISTANT_LANGUAGE', 'ru')
        self.persona = os.getenv(
            'AI_ASSISTANT_PERSONA',
            'Ты опытный финансовый аналитик и трейдер.'
        )
        self.max_watchlist = int(os.getenv('MAX_WATCHLIST_SIZE', '20'))
        self.notifications_paused = False

    def set_bot(self, bot):
        self.bot = bot

    async def process_message(self, message: str, sender: str = 'unknown') -> str:
        message = message.strip()

        if not message:
            return "❓ Пустое сообщение. Напишите /помощь для списка команд."

        if message.startswith('/'):
            parts = message.split(maxsplit=1)
            command = parts[0][1:].lower()
            argument = parts[1].strip() if len(parts) > 1 else ''
        else:
            command = 'вопрос'
            argument = message

        self.db.save_assistant_interaction(message, '', command)

        if command in ['помощь', 'help', 'команды']:
            response = self.HELP_TEXT

        elif command in ['анализ', 'разбор', 'analyze']:
            response = await self._analyze_asset(argument)

        elif command in ['совет', 'адвайз', 'advice']:
            response = await self._get_advice()

        elif command in ['добавить', 'add', 'мониторинг+']:
            response = await self._add_to_watchlist(argument, sender)

        elif command in ['удалить', 'remove', 'убрать']:
            response = await self._remove_from_watchlist(argument)

        elif command in ['мониторинг', 'список', 'watchlist']:
            response = self._get_watchlist_info()

        elif command in ['цены', 'prices']:
            response = await self._get_prices()

        elif command in ['новости', 'news']:
            response = await self._get_news(argument)

        elif command in ['сигналы', 'signals']:
            response = self._get_signals()

        elif command in ['портфель', 'баланс', 'portfolio']:
            response = self._get_portfolio()

        elif command in ['лучшее', 'лучший', 'best']:
            response = await self._get_best_pick()

        elif command in ['статус', 'стат', 'status']:
            response = self._get_status()

        elif command in ['пауза', 'стоп', 'pause']:
            self.notifications_paused = True
            response = "⏸️ Уведомления приостановлены.\nНапишите /старт для возобновления."

        elif command in ['старт', 'продолжить', 'возобновить', 'resume']:
            self.notifications_paused = False
            response = "▶️ Уведомления возобновлены."

        elif command == 'вопрос':
            response = await self._answer_free_question(message)

        else:
            response = f"❓ Неизвестная команда: /{command}\nНапишите /помощь для списка команд."

        return response

    async def _analyze_asset(self, asset_name: str) -> str:
        if not asset_name:
            return "📊 Укажите актив для анализа.\nПример: /анализ bitcoin"

        asset_key = self._find_asset_key(asset_name)

        if not asset_key:
            return await self._search_and_analyze(asset_name)

        if self.bot and asset_key in self.bot.signals:
            signal = self.bot.signals[asset_key]
            tech = signal.get('technical', {})

            msg = f"📊 АНАЛИЗ: {signal['topic_ru'].upper()}\n"
            msg += f"━━━━━━━━━━━━━━━━━━\n"
            msg += f"💰 Цена: ${signal['price']:.6f}\n"
            msg += f"🎯 Действие: {signal['action']} ({signal['confidence']}%)\n\n"

            msg += f"📈 ИНДИКАТОРЫ:\n"
            msg += f"• RSI: {tech.get('rsi', 0):.1f}\n"
            msg += f"• Stochastic: {tech.get('stochastic_k', 0):.1f}\n"
            msg += f"• Тренд: {tech.get('trend', '?')}\n"
            msg += f"• EMA: {tech.get('ema_cross', 'none')}\n\n"

            if signal.get('reasoning_details'):
                msg += f"💡 ОБОСНОВАНИЕ:\n"
                for r in signal['reasoning_details'][:3]:
                    msg += f"• {r}\n"

            ai_insight = await self._get_ai_insight(asset_key, signal)
            if ai_insight:
                msg += f"\n🤖 AI КОММЕНТАРИЙ:\n{ai_insight}"

            return msg

        return f"⚠️ Нет данных по активу '{asset_name}'.\nПопробуйте: /мониторинг — список доступных."

    async def _search_and_analyze(self, query: str) -> str:
        try:
            url = "https://api.coingecko.com/api/v3/search"
            params = {'query': query}

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params,
                                       timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status != 200:
                        return f"❌ Не удалось найти '{query}'"

                    data = await resp.json()
                    coins = data.get('coins', [])

                    if not coins:
                        return f"❌ Актив '{query}' не найден.\nПопробуйте другой тикер."

                    coin = coins[0]
                    coin_id = coin.get('id')
                    symbol = coin.get('symbol', '').upper()
                    name = coin.get('name', '')

                    price_data = await self._fetch_coingecko_price(coin_id)
                    if not price_data:
                        return f"⚠️ Нашёл {name} ({symbol}), но не смог получить цену."

                    msg = f"🔍 НАЙДЕН АКТИВ: {name} ({symbol})\n"
                    msg += f"━━━━━━━━━━━━━━━━━━\n"
                    msg += f"💰 Цена: ${price_data.get('usd', 0):.6f}\n"

                    if 'usd_24h_change' in price_data:
                        change = price_data['usd_24h_change']
                        emoji = "📈" if change > 0 else "📉"
                        msg += f"{emoji} За 24ч: {change:+.2f}%\n"

                    if 'market_cap' in price_data:
                        msg += f"💼 Капитализация: ${price_data.get('market_cap', 0):,.0f}\n"

                    msg += f"\n💡 Хотите добавить на мониторинг?\n"
                    msg += f"Напишите: /добавить {symbol}"

                    return msg

        except Exception as e:
            return f"❌ Ошибка поиска: {e}"

    async def _fetch_coingecko_price(self, coin_id: str) -> Optional[Dict]:
        try:
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': 'usd',
                'include_market_cap': 'true',
                'include_24hr_change': 'true'
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params,
                                       timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    if resp.status != 200:
                        return None
                    data = await resp.json()
                    return data.get(coin_id)
        except:
            return None

    async def _get_advice(self) -> str:
        if not self.bot:
            return "⚠️ Бот ещё не инициализирован."

        context = []
        for topic, signal in self.bot.signals.items():
            context.append(
                f"{topic}: {signal['action']} ({signal['confidence']}%), "
                f"RSI={signal['technical'].get('rsi', 50):.0f}"
            )

        context_text = "\n".join(context)

        prompt = f"""{self.persona}

ТЕКУЩИЕ СИГНАЛЫ ПО АКТИВАМ:
{context_text}

Дай краткий торговый совет на сегодня (3-5 предложений):
1. Общее состояние рынка
2. Лучшая возможность для покупки
3. Чего стоит избегать
4. Главный риск дня

Отвечай конкретно, без воды."""

        response = await self.ollama._call_model(prompt, max_tokens=400)

        if response:
            return f"💡 СОВЕТ АНАЛИТИКА:\n━━━━━━━━━━━━━━━━━━\n{response}"
        return "⚠️ Не удалось получить совет. Попробуйте позже."

    async def _add_to_watchlist(self, argument: str, sender: str) -> str:
        if not argument:
            return "➕ Укажите актив для добавления.\nПример: /добавить pepe"

        current = self.db.get_watchlist()
        if len(current) >= self.max_watchlist:
            return f"❌ Список наблюдения полон ({self.max_watchlist}).\nУдалите что-нибудь: /удалить <тикер>"

        parts = argument.split()
        ticker = parts[0].lower()

        try:
            url = "https://api.coingecko.com/api/v3/search"
            params = {'query': ticker}

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params,
                                       timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status != 200:
                        return "❌ CoinGecko недоступен."

                    data = await resp.json()
                    coins = data.get('coins', [])

                    if not coins:
                        return f"❌ Актив '{ticker}' не найден в CoinGecko."

                    coin = coins[0]
                    coin_id = coin.get('id')
                    symbol = coin.get('symbol', ticker).lower()
                    name = coin.get('name', symbol)

                    success = self.db.add_to_watchlist(
                        ticker=symbol,
                        display_name=name,
                        coingecko_id=coin_id,
                        category='crypto',
                        added_by=sender
                    )

                    if success:
                        if self.bot:
                            await self.bot.add_dynamic_topic(symbol, name, coin_id)

                        return (f"✅ Добавлено на мониторинг!\n"
                               f"🪙 {name} ({symbol.upper()})\n"
                               f"🔗 CoinGecko ID: {coin_id}\n\n"
                               f"📊 Анализ будет в следующем цикле.")
                    else:
                        return "❌ Ошибка добавления в базу."

        except Exception as e:
            return f"❌ Ошибка: {e}"

    async def _remove_from_watchlist(self, argument: str) -> str:
        if not argument:
            return "➖ Укажите актив для удаления.\nПример: /удалить pepe"

        ticker = argument.split()[0].lower()

        success = self.db.remove_from_watchlist(ticker)

        if success:
            if self.bot:
                self.bot.remove_dynamic_topic(ticker)
            return f"✅ {ticker.upper()} удалён с мониторинга."
        else:
            return f"❌ Актив '{ticker}' не найден в списке мониторинга."

    def _get_watchlist_info(self) -> str:
        base_assets = list(self.bot.TOPICS.keys()) if self.bot else []
        dynamic = self.db.get_watchlist()

        msg = f"📋 АКТИВЫ НА МОНИТОРИНГЕ\n"
        msg += f"━━━━━━━━━━━━━━━━━━\n"
        msg += f"🔹 Базовые ({len(base_assets)}):\n"
        for asset in base_assets:
            msg += f"  • {asset}\n"

        if dynamic:
            msg += f"\n🔸 Пользовательские ({len(dynamic)}):\n"
            for item in dynamic:
                msg += f"  • {item['ticker'].upper()} — {item['display_name']}\n"

        msg += f"\n💡 Добавить: /добавить <тикер>\n"
        msg += f"💡 Удалить: /удалить <тикер>"

        return msg

    async def _get_prices(self) -> str:
        if not self.bot:
            return "⚠️ Бот ещё не инициализирован."

        msg = f"💰 ТЕКУЩИЕ ЦЕНЫ\n"
        msg += f"━━━━━━━━━━━━━━━━━━\n"

        for topic, signal in self.bot.signals.items():
            price = signal.get('price', 0)
            action = signal.get('action', 'HOLD')
            emoji = "🟢" if action == 'LONG' else "🔴" if action == 'SHORT' else "⚪"

            if price < 1:
                price_str = f"${price:.6f}"
            else:
                price_str = f"${price:,.2f}"

            msg += f"{emoji} {topic:<15} {price_str}\n"

        msg += f"\n⏰ Обновлено: {datetime.now().strftime('%H:%M:%S')}"

        return msg

    async def _get_news(self, argument: str) -> str:
        if not argument:
            return "📰 Укажите актив.\nПример: /новости bitcoin"

        asset_key = self._find_asset_key(argument)

        if not asset_key:
            return f"❌ Актив '{argument}' не найден."

        if self.bot:
            news_list = await self.bot.news.fetch_news(asset_key)

            if not news_list:
                return f"📰 Нет свежих новостей по '{argument}'."

            msg = f"📰 НОВОСТИ: {argument.upper()}\n"
            msg += f"━━━━━━━━━━━━━━━━━━\n"

            for n in news_list[:5]:
                msg += f"• {n['title'][:80]}\n"

            return msg

        return "⚠️ Бот ещё не инициализирован."

    def _get_signals(self) -> str:
        if not self.bot:
            return "⚠️ Бот ещё не инициализирован."

        msg = f"🎯 АКТИВНЫЕ СИГНАЛЫ\n"
        msg += f"━━━━━━━━━━━━━━━━━━\n"

        for topic, signal in self.bot.signals.items():
            action = signal.get('action', 'HOLD')
            confidence = signal.get('confidence', 0)
            emoji = "🟢" if action == 'LONG' else "🔴" if action == 'SHORT' else "⚪"

            if action != 'HOLD':
                msg += f"{emoji} {topic.upper()}: {action} ({confidence}%)\n"
                msg += f"   Вход: ${signal.get('entry_ideal', 0):.6f}\n"
                msg += f"   Стоп: ${signal.get('stop_loss', 0):.6f}\n"
                msg += f"   Цель: ${signal.get('take_profit', 0):.6f}\n\n"

        if not any(s.get('action') != 'HOLD' for s in self.bot.signals.values()):
            msg += "⚪ Нет активных сигналов. Рынок в ожидании."

        return msg

    def _get_portfolio(self) -> str:
        if not self.bot:
            return "⚠️ Бот ещё не инициализирован."

        stats = self.db.get_stats()

        msg = f"💼 ПОРТФЕЛЬ\n"
        msg += f"━━━━━━━━━━━━━━━━━━\n"
        msg += f"💰 Баланс: ${self.bot.balance:.2f}\n"
        msg += f"📊 Сигналов: {stats.get('total_signals', 0)}\n"
        msg += f"💼 Сделок: {stats.get('total_trades', 0)}\n"
        msg += f"🎯 Win Rate: {stats.get('win_rate', 0):.1f}%\n"
        msg += f"💵 PnL: ${stats.get('total_pnl', 0):.2f}\n"
        msg += f"📈 Открытых позиций: {stats.get('current_positions', 0)}"

        return msg

    async def _get_best_pick(self) -> str:
        if not self.bot:
            return "⚠️ Бот ещё не инициализирован."

        best = None
        best_conf = 0

        for topic, signal in self.bot.signals.items():
            if signal.get('action') == 'LONG' and signal.get('confidence', 0) > best_conf:
                best = signal
                best_conf = signal.get('confidence', 0)

        if not best:
            return "🔍 Сейчас нет явных возможностей для покупки.\nРынок в режиме ожидания."

        msg = f"🏆 ЛУЧШАЯ ВОЗМОЖНОСТЬ СЕЙЧАС:\n"
        msg += f"━━━━━━━━━━━━━━━━━━\n"
        msg += f"🟢 {best['topic_ru'].upper()}\n"
        msg += f"📊 Уверенность: {best_conf}%\n"
        msg += f"💰 Цена: ${best['price']:.6f}\n"
        msg += f"🎯 Цель: ${best.get('take_profit', 0):.6f}\n"
        msg += f"🛑 Стоп: ${best.get('stop_loss', 0):.6f}\n"

        if best.get('reasoning_details'):
            msg += f"\n💡 Почему:\n"
            for r in best['reasoning_details'][:3]:
                msg += f"• {r}\n"

        return msg

    def _get_status(self) -> str:
        ai_stats = self.ollama.get_stats()

        msg = f"⚙️ СТАТУС БОТА\n"
        msg += f"━━━━━━━━━━━━━━━━━━\n"
        msg += f"🤖 AI модель: {self.ollama.model}\n"
        msg += f"📊 AI запросов: {ai_stats['calls']} (успешно: {ai_stats['success']})\n"
        msg += f"⏱️ Среднее время ответа: {ai_stats['avg_response_time']}s\n"
        msg += f"🔔 Уведомления: {'⏸️ пауза' if self.notifications_paused else '▶️ активны'}\n"
        msg += f"📈 Активов на мониторинге: {len(self.bot.TOPICS) if self.bot else 0}\n"
        msg += f"⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        return msg

    async def _answer_free_question(self, question: str) -> str:
        context = ""
        if self.bot and self.bot.signals:
            signals_summary = []
            for topic, signal in self.bot.signals.items():
                signals_summary.append(
                    f"{topic}: {signal['action']} ({signal['confidence']}%)"
                )
            context = "\nТекущие сигналы: " + ", ".join(signals_summary)

        prompt = f"""{self.persona}
{context}

Вопрос пользователя: {question}

Ответь кратко (2-4 предложения), по делу, на русском языке.
Если вопрос не по теме трейдинга, вежливо напомни о своей специализации."""

        response = await self.ollama._call_model(prompt, max_tokens=300)

        if response:
            return f"🤖 {response}"
        return "⚠️ Не удалось сформулировать ответ. Попробуйте перефразировать."

    async def _get_ai_insight(self, asset_key: str, signal: Dict) -> str:
        prompt = f"""{self.persona}

Дай краткий комментарий по активу {asset_key.upper()} (1-2 предложения):
- Действие: {signal.get('action')}
- Уверенность: {signal.get('confidence')}%
- RSI: {signal.get('technical', {}).get('rsi', 50):.0f}
- Тренд: {signal.get('technical', {}).get('trend', 'unknown')}

На что обратить внимание трейдеру?"""

        response = await self.ollama._call_model(prompt, max_tokens=150)
        return response if response else ""

    def _find_asset_key(self, query: str) -> Optional[str]:
        if not self.bot:
            return None

        query_lower = query.lower().strip()

        if query_lower in self.bot.TOPICS:
            return query_lower

        for key, display in self.bot.TOPICS.items():
            if query_lower in key.lower() or query_lower in display.lower():
                return key

        synonyms = {
            'btc': 'bitcoin', 'биткоин': 'bitcoin', 'биток': 'bitcoin',
            'eth': 'ethereum', 'эфир': 'ethereum', 'эфириум': 'ethereum',
            'gold': 'золото', 'нефть': 'нефть', 'oil': 'нефть',
            'sber': 'сбербанк', 'сбер': 'сбербанк',
            'usd': 'рубль-доллар', 'доллар': 'рубль-доллар',
        }

        if query_lower in synonyms:
            target = synonyms[query_lower]
            if target in self.bot.TOPICS:
                return target

        return None


# ============================================================================
# NTFY LISTENER (с защитой от бесконечной петли подключений)
# ============================================================================
class NtfyListener:
    """Асинхронный слушатель команд из Ntfy с защитой от rapid reconnect"""

    def __init__(self, ntfy_url: str, topic_in: str, topic_out: str,
                 assistant: AIAssistant, notifier: NtfyNotifier):
        # Убираем topic_out из base_url если он там случайно оказался
        base_url = ntfy_url.rstrip('/')
        if base_url.endswith(f'/{topic_out}'):
            base_url = base_url[:-len(topic_out)-1]
        if base_url.endswith(f'/{topic_in}'):
            base_url = base_url[:-len(topic_in)-1]

        self.ntfy_url = base_url
        self.topic_in = topic_in
        self.topic_out = topic_out
        self.assistant = assistant
        self.notifier = notifier
        self.enabled = os.getenv('AI_ASSISTANT_ENABLED', 'true').lower() == 'true'
        self.last_message_time = 0

        # Экспоненциальный откат для HTTP 429
        self.backoff_delay = 30
        self.max_backoff = 300
        self.reconnect_count = 0

        # Защита от бесконечной петли
        self.reconnect_times = []          # Времена последних переподключений
        self.min_reconnect_delay = 5       # Минимальная пауза 5 сек
        self.rapid_threshold = 3           # Больше 3 переподключений за минуту = проблема
        self.messages_received = 0         # Счётчик полученных сообщений

        self.listen_url = f"{self.ntfy_url}/{self.topic_in}/json"

        if self.enabled:
            logger.info(f"🎧 Ntfy Listener base URL: {self.ntfy_url}")
            logger.info(f"🎧 Ntfy Listener URL: {self.listen_url}")

    async def listen(self):
        if not self.enabled:
            logger.info("🎧 Ntfy Listener отключен")
            return

        # Стартовая задержка для инициализации бота
        await asyncio.sleep(10)
        logger.info("🎧 Начинаем прослушивание команд...")

        while True:
            try:
                connect_start = time.time()
                await self._listen_once()
                connect_duration = time.time() - connect_start

                # Отслеживание частоты переподключений
                self._track_reconnect(connect_duration)

            except asyncio.CancelledError:
                logger.info("🎧 Listener остановлен")
                break
            except Exception as e:
                logger.warning(f"🎧 Listener error: {e}, переподключение через 30 сек")
                await asyncio.sleep(30)

    def _track_reconnect(self, duration: float):
        """Отслеживание частоты переподключений"""
        now = time.time()

        # Очищаем старые записи (старше 1 минуты)
        self.reconnect_times = [t for t in self.reconnect_times if now - t < 60]
        self.reconnect_times.append(now)

        # Если подключение было коротким (< 10 сек) — значит что-то не так
        if duration < 10:
            logger.warning(
                f"⚠️ Подключение длилось всего {duration:.1f}с (норма: 60с+). "
                f"Это может означать проблемы с сервером."
            )

        # Защита от бесконечной петли
        rapid_count = len(self.reconnect_times)
        if rapid_count >= self.rapid_threshold:
            emergency_delay = 60  # Принудительная пауза 60 сек
            logger.error(
                f"🚨 Обнаружена петля переподключений: {rapid_count} за минуту! "
                f"Принудительная пауза {emergency_delay} сек..."
            )
            self.backoff_delay = emergency_delay
            # Очищаем историю, чтобы не срабатывало повторно сразу
            self.reconnect_times = []

    async def _listen_once(self):
        # Параметры для SSE (Server-Sent Events)
        params = {
            'poll': '1',
            'timeout': '60',
        }

        headers = {
            'Cache-Control': 'no-cache',
            'Accept': 'text/event-stream',
            'User-Agent': 'TradingBot/1.0 (AI Assistant)',
        }

        logger.info(f"🎧 Подключение к {self.listen_url}")

        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(self.listen_url, params=params, headers=headers,
                                       timeout=aiohttp.ClientTimeout(total=None,
                                                                    sock_read=90,
                                                                    sock_connect=30)) as resp:

                    # === ОБРАБОТКА ОШИБОК ===

                    if resp.status == 429:
                        self.reconnect_count += 1
                        delay = self.backoff_delay
                        logger.warning(
                            f"⚠️ HTTP 429 (rate limit, попытка #{self.reconnect_count}). "
                            f"Ждём {delay} сек..."
                        )
                        await asyncio.sleep(delay)
                        self.backoff_delay = min(self.backoff_delay * 2, self.max_backoff)
                        return

                    if resp.status == 404:
                        logger.error(f"❌ Топик '{self.topic_in}' не найден. Проверьте .env")
                        await asyncio.sleep(60)
                        return

                    if resp.status == 401 or resp.status == 403:
                        logger.error(f"❌ Авторизация не пройдена (HTTP {resp.status})")
                        await asyncio.sleep(60)
                        return

                    if resp.status != 200:
                        logger.warning(f"🎧 HTTP {resp.status}: {self.listen_url}")
                        await asyncio.sleep(30)
                        return

                    # === УСПЕШНОЕ ПОДКЛЮЧЕНИЕ ===
                    self.backoff_delay = 30
                    self.reconnect_count = 0
                    logger.info(f"✅ Подключено к {self.topic_in}. Ожидание сообщений...")

                    # Минимальная пауза чтобы дать серверу "выдохнуть"
                    await asyncio.sleep(1)

                    # Читаем SSE поток
                    message_count = 0
                    async for line in resp.content:
                        line_str = line.decode('utf-8', errors='ignore').strip()

                        if not line_str:
                            # Пустая строка — heartbeat от сервера
                            continue

                        # Проверяем что это валидный JSON перед парсингом
                        if not line_str.startswith('{'):
                            logger.debug(f"🎧 Пропуск не-JSON: {line_str[:50]}")
                            continue

                        try:
                            event = json.loads(line_str)
                            message_count += 1
                            self.messages_received += 1
                            await self._handle_event(event)
                        except json.JSONDecodeError as e:
                            logger.debug(f"🎧 JSON decode error: {e} | line: {line_str[:80]}")
                            continue
                        except Exception as e:
                            logger.error(f"🎧 Event error: {e}")

                    # Если цикл завершился (сервер закрыл соединение)
                    if message_count == 0:
                        logger.info(f"🎧 Соединение закрыто сервером (0 сообщений)")
                    else:
                        logger.info(f"🎧 Соединение закрыто (получено {message_count} сообщений)")

                    # Обязательная пауза перед переподключением
                    await asyncio.sleep(self.min_reconnect_delay)

            except asyncio.TimeoutError:
                logger.info("🎧 Таймаут SSE-соединения (90 сек), переподключаемся...")
                await asyncio.sleep(self.min_reconnect_delay)
            except aiohttp.ClientError as e:
                logger.warning(f"🎧 Соединение закрыто: {type(e).__name__}")
                await asyncio.sleep(self.min_reconnect_delay)
            except Exception as e:
                logger.error(f"🎧 Непредвиденная ошибка: {type(e).__name__}: {e}")
                await asyncio.sleep(10)

    async def _handle_event(self, event: Dict):
        if event.get('event') != 'message':
            return

        message = event.get('message', '').strip()
        sender = event.get('user', 'anonymous')
        msg_time = event.get('time', 0)

        if msg_time <= self.last_message_time:
            logger.debug(f"🎧 Пропускаем дубликат (time={msg_time})")
            return
        self.last_message_time = msg_time

        if not message:
            return

        logger.info(f"📨 Получена команда от {sender}: {message[:80]}")

        is_control_command = any(
            message.lower().startswith(f'/{cmd}')
            for cmd in ['старт', 'пауза', 'помощь', 'статус', 'стоп', 'возобновить']
        )

        if self.assistant.notifications_paused and not is_control_command:
            response = "⏸️ Уведомления на паузе.\nНапишите /старт для возобновления."
        else:
            try:
                response = await self.assistant.process_message(message, sender)
            except Exception as e:
                logger.error(f"❌ Ошибка обработки команды: {e}")
                import traceback
                traceback.print_exc()
                response = f"❌ Ошибка обработки: {e}"

        if response:
            await self._send_response(response, message)

    async def _send_response(self, response: str, original_command: str):
        try:
            title = f"🤖 Ответ на: {original_command[:30]}"
            clean_title = re.sub(r'[^\x00-\x7F]+', '', title).strip()[:100]

            headers = {
                'Title': clean_title,
                'Priority': '3',
                'Tags': 'robot_face'
            }

            url = f"{self.ntfy_url}/{self.topic_out}"

            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=response.encode('utf-8'),
                                       headers=headers,
                                       timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        logger.info(f"📤 Ответ отправлен в {self.topic_out} ({len(response)} симв)")
                    else:
                        logger.warning(f"📤 Ошибка отправки: HTTP {resp.status}")

        except Exception as e:
            logger.error(f"❌ Ошибка отправки ответа: {e}")


# ============================================================================
# TRADING BOT
# ============================================================================
class TradingBot:
    TOPICS = {
        'нефть': 'Brent Crude Oil',
        'золото': 'Gold (XAU/USD)',
        'рубль-доллар': 'USD/RUB',
        'сбербанк': 'Sberbank',
        'usdt': 'Tether (USDT/RUB)',
        'usdc': 'USD Coin (USDC/RUB)',
        'bitcoin': 'Bitcoin (BTC/USD)',
        'ethereum': 'Ethereum (ETH/USD)',
        'sbgd': os.getenv('CUSTOM_TOKEN_1_DISPLAY', 'SBGD Token'),
    }

    def __init__(self, initial_balance: float = 10000):
        self.balance = initial_balance
        self.positions = {}
        self.signals = {}
        self.technical_cache = {}
        self.market_overview = None
        self.opinions_cache = {}

        self.db = DatabaseManager()
        self.price_provider = PriceProvider()
        self.tech = TechnicalAnalyzer(self.price_provider)
        self.news = NewsAggregator()
        self.signal_gen = SignalGenerator(initial_balance)
        self.notifier = NtfyNotifier()
        self.ai = OllamaAnalyzer()
        self.daily_analyzer = DailyOutlookAnalyzer(self.TOPICS)
        self.market_analyzer = MarketOverviewAnalyzer(
            self.price_provider, self.news, self.ai
        )
        self.opinion_analyzer = AnalystOpinionAnalyzer(self.ai)

        self.notification_mgr = NotificationManager()

        self.assistant = AIAssistant(self.ai, self.db)
        self.assistant.set_bot(self)

        self._load_watchlist_from_db()

        self.ntfy_listener = NtfyListener(
            ntfy_url=os.getenv('NTFY_URL', 'http://rpg_ntfy:80'),
            topic_in=os.getenv('NTFY_TOPIC_IN', 'trading_in'),
            topic_out=os.getenv('NTFY_TOPIC_OUT', 'trading_signals'),
            assistant=self.assistant,
            notifier=self.notifier
        )

        logger.info(f"💰 Бот v4.8 (финал). Баланс: ${self.balance:.2f}")
        logger.info(f"🤖 Ассистент: {'✅ включен' if os.getenv('AI_ASSISTANT_ENABLED', 'true').lower() == 'true' else '❌ отключен'}")

    def _load_watchlist_from_db(self):
        watchlist = self.db.get_watchlist()
        for item in watchlist:
            ticker = item['ticker']
            if ticker not in self.TOPICS:
                self.TOPICS[ticker] = item['display_name']
                self.price_provider.COINGECKO_IDS[ticker] = item['coingecko_id']
                logger.info(f"📋 Из БД: {ticker} → {item['display_name']}")

    async def add_dynamic_topic(self, ticker: str, display_name: str, coingecko_id: str):
        if ticker in self.TOPICS:
            logger.info(f"ℹ️ {ticker} уже в мониторинге")
            return

        self.TOPICS[ticker] = display_name
        self.price_provider.COINGECKO_IDS[ticker] = coingecko_id
        self.price_provider.FALLBACK_PRICES[ticker] = 0.001

        self.news.rss_feeds[ticker] = [
            f'https://news.google.com/rss/search?q={ticker}+crypto&hl=en-US&gl=US&ceid=US:en',
        ]

        self.news.keywords[ticker] = {
            'positive': ['рост', 'ралли', 'bullish', 'rally', 'gain', 'surge', 'adoption'],
            'negative': ['падение', 'взлом', 'скам', 'dump', 'crash', 'hack', 'scam']
        }

        self.opinion_analyzer.TOPIC_CATEGORIES[ticker] = 'альткоины'
        self.opinion_analyzer.TOPIC_KEYWORDS[ticker] = [ticker, ticker.lower()]

        logger.info(f"➕ Динамически добавлен: {ticker} ({display_name})")

    def remove_dynamic_topic(self, ticker: str):
        if ticker in self.TOPICS:
            del self.TOPICS[ticker]
            logger.info(f"➖ Удалён из мониторинга: {ticker}")

            if ticker in self.signals:
                del self.signals[ticker]

    async def run_cycle(self):
        logger.info("=" * 60)
        logger.info(f"🔄 Цикл {datetime.now().strftime('%H:%M:%S')}")

        should_send_briefing = self.notification_mgr.should_send_morning_briefing()
        should_send_summary = self.notification_mgr.should_send_evening_summary()

        if should_send_briefing:
            logger.info("🌅 Отправляем утренний брифинг!")
        if should_send_summary:
            logger.info("🌆 Отправляем вечернюю сводку!")

        cycle_signals = {}
        urgent_signals = []
        changed_signals = []

        async with ClientSession() as session:
            tasks = [
                self._process_topic(topic, topic_ru, session)
                for topic, topic_ru in self.TOPICS.items()
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        for topic, result in zip(self.TOPICS.keys(), results):
            if isinstance(result, Exception):
                logger.error(f"❌ {topic}: {result}")
                continue
            if result:
                cycle_signals[topic] = result
                self.signals[topic] = result

                if self.notification_mgr.should_send_urgent_signal(topic, result):
                    urgent_signals.append((topic, result))
                    logger.info(f"🚨 {topic}: срочный сигнал ({result['confidence']}%)")

                if self.notification_mgr.is_signal_changed(topic, result):
                    changed_signals.append((topic, result))
                    logger.info(f"🔄 {topic}: сигнал изменился на {result['action']}")

                self.notification_mgr.update_signal_history(topic, result)

        if should_send_briefing and cycle_signals:
            await self._send_morning_briefing()
            self.notification_mgr.mark_briefing_sent()

        if should_send_summary and cycle_signals:
            await self._send_evening_summary()
            self.notification_mgr.mark_summary_sent()

        for topic, signal in urgent_signals:
            if not self.notification_mgr.is_quiet_hours():
                self.notifier.send_signal_notification(
                    topic, signal, signal['price'], signal['prediction'],
                    signal.get('ai_analysis'), signal.get('ai_news_data'),
                    signal.get('key_factors'),
                    is_urgent=True
                )

        for topic, signal in changed_signals:
            if signal['confidence'] >= 60 and not self.notification_mgr.is_quiet_hours():
                logger.info(f"🔄 Отправляем уведомление о развороте {topic}")
                self.notifier.send_signal_notification(
                    topic, signal, signal['price'], signal['prediction'],
                    signal.get('ai_analysis'), signal.get('ai_news_data'),
                    signal.get('key_factors'),
                    is_urgent=False
                )

        logger.info(f"✅ Цикл завершён. Сигналов: {len(cycle_signals)}, "
                   f"Срочных: {len(urgent_signals)}, Разворотов: {len(changed_signals)}")
        return cycle_signals

    async def _send_morning_briefing(self):
        try:
            logger.info("🌅 Формирую утренний брифинг...")

            market_overview = None
            if self.market_analyzer.enabled:
                async with ClientSession() as session:
                    market_overview = await self.market_analyzer.analyze_market_overview(session)
                self.market_overview = market_overview
                if market_overview and market_overview.get('available'):
                    self.db.save_market_overview(market_overview)

            opinions_overview = None
            if self.opinion_analyzer.enabled and self.opinions_cache:
                opinions_overview = self.opinion_analyzer.get_market_overview_opinions(
                    self.opinions_cache
                )

            outlook = await self.daily_analyzer.analyze_daily_outlook(
                self.signals, self.technical_cache
            )

            if not outlook.get('ready'):
                logger.warning(f"⚠️ Брифинг не готов: {outlook.get('reason')}")
                return

            outlook['market_overview'] = market_overview
            outlook['opinions_overview'] = opinions_overview

            ai_comment = ""
            if self.ai.enabled:
                ai_comment = await self.ai.generate_briefing_comment(outlook)

            self.notifier.send_morning_briefing(outlook, ai_comment)
            logger.info("✅ Утренний брифинг отправлен!")

        except Exception as e:
            logger.error(f"❌ Ошибка брифинга: {e}")
            import traceback
            traceback.print_exc()

    async def _send_evening_summary(self):
        try:
            logger.info("🌆 Формирую вечернюю сводку...")

            title = f"🌆 ВЕЧЕРНЯЯ СВОДКА - {datetime.now().strftime('%H:%M')}"
            msg = f"📊 ИТОГИ ДНЯ\n"
            msg += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            msg += f"📅 {datetime.now().strftime('%A, %d %B %Y')}\n\n"

            changes = self.notification_mgr.get_signal_changes_summary()
            if changes:
                msg += f"📈 СИГНАЛЫ ЗА ДЕНЬ:\n"
                for change in changes:
                    emoji = "🟢" if change['action'] == 'LONG' else "🔴" if change['action'] == 'SHORT' else "⚪"
                    msg += f"{emoji} {change['topic'].upper()}: {change['action']} "
                    msg += f"({change['confidence']}%) — {change['age_hours']}ч назад\n"

            msg += f"\n📊 ТЕКУЩЕЕ СОСТОЯНИЕ:\n"
            for topic, signal in self.signals.items():
                emoji = "🟢" if signal['action'] == 'LONG' else "🔴" if signal['action'] == 'SHORT' else "⚪"
                msg += f"{emoji} {topic}: {signal['action']} ({signal['confidence']}%) "
                msg += f"RSI:{signal['technical'].get('rsi', 0):.0f}\n"

            stats = self.db.get_stats()
            if stats:
                msg += f"\n📈 СТАТИСТИКА:\n"
                msg += f"   Сигналов: {stats.get('total_signals', 0)}\n"
                msg += f"   Сделок: {stats.get('total_trades', 0)}\n"
                msg += f"   Win Rate: {stats.get('win_rate', 0):.1f}%\n"
                msg += f"   PnL: ${stats.get('total_pnl', 0):.2f}\n"

            self.notifier.send_notification(title, msg, priority=2, tags=['sunset', 'bar_chart'])
            logger.info("✅ Вечерняя сводка отправлена!")

        except Exception as e:
            logger.error(f"❌ Ошибка вечерней сводки: {e}")

    async def _process_topic(self, topic: str, topic_ru: str, session: ClientSession):
        try:
            technical = await self.tech.analyze(topic, session)
            self.technical_cache[topic] = technical

            if topic in ['usdt', 'usdc']:
                usdrub = await self.price_provider.get_current_price('рубль-доллар', session)
                technical['price_rub'] = technical.get('price', 1.0) * usdrub

            if topic == 'sbgd':
                usdrub = await self.price_provider.get_current_price('рубль-доллар', session)
                technical['price_rub'] = technical.get('price', 0) * usdrub

            news_list = await self.news.fetch_news(topic)
            for n in news_list:
                self.db.save_news(n)

            sentiment_data = self.news.analyze_sentiment(topic, news_list)

            opinion_data = None
            if self.opinion_analyzer.enabled:
                opinions = await self.opinion_analyzer.fetch_opinions(topic, session)
                if opinions:
                    opinion_data = await self.opinion_analyzer.analyze_opinions(topic, opinions)
                    if opinion_data.get('available'):
                        self.opinions_cache[topic] = opinion_data
                        self.db.save_opinion(topic, opinion_data)

            ai_news_data = None
            if self.ai.enabled and self.ai.use_for_news and news_list:
                logger.info(f"🤖 {topic}: AI анализ новостей...")
                ai_news_data = await self.ai.analyze_news_context(
                    topic, news_list, technical.get('price', 0)
                )
                if ai_news_data.get('ai_available'):
                    logger.info(f"🤖 {topic} AI: {ai_news_data.get('sentiment_ai')} "
                               f"({ai_news_data.get('confidence_ai', 0)}%)")

            signal = self.signal_gen.generate_signal(
                topic, topic_ru, technical, sentiment_data, ai_news_data,
                opinion_data
            )
            if signal is None:
                return None

            if topic in ['usdt', 'usdc']:
                usdrub = await self.price_provider.get_current_price('рубль-доллар', session)
                signal['price_rub'] = signal['price'] * usdrub
                signal['stop_loss_rub'] = signal['stop_loss'] * usdrub
                signal['take_profit_rub'] = signal['take_profit'] * usdrub

            if topic == 'sbgd':
                usdrub = await self.price_provider.get_current_price('рубль-доллар', session)
                signal['price_rub'] = signal['price'] * usdrub
                signal['stop_loss_rub'] = signal['stop_loss'] * usdrub
                signal['take_profit_rub'] = signal['take_profit'] * usdrub

            ai_analysis = ""
            if (self.ai.enabled and self.ai.use_for_signals and
                signal['action'] != 'HOLD' and signal['confidence'] >= 60):
                logger.info(f"🤖 {topic}: AI объяснение сигнала...")
                ai_analysis = await self.ai.explain_signal(topic, signal, ai_news_data)
                signal['ai_analysis'] = ai_analysis

            self.db.save_signal({
                'topic': topic, 'action': signal['action'],
                'confidence': signal['confidence'], 'sentiment': signal['sentiment'],
                'sentiment_score': signal['sentiment_score'],
                'news_count': signal['news_count'], 'reasoning': signal['reasoning'],
                'ai_analysis': ai_analysis, 'price': signal['price'],
                'prediction': signal['prediction'],
                'risk_level': signal['risk_level']['level']
            })

            logger.info(f"📊 {topic}: {signal['action']} (conf={signal['confidence']}%, "
                       f"RSI={signal['technical']['rsi']:.0f}, "
                       f"Stoch={signal['technical'].get('stochastic_k', 50):.0f}, "
                       f"EMA={signal['technical'].get('ema_cross', 'none')})")

            return signal

        except Exception as e:
            logger.error(f"❌ {topic}: {e}")
            import traceback
            traceback.print_exc()
            return None


# ============================================================================
# MAIN
# ============================================================================
async def main():
    logger.info("🚀 Торговый бот v4.8...")

    try:
        bot = TradingBot(float(os.getenv('INITIAL_BALANCE', '10000')))
    except Exception as e:
        logger.error(f"❌ Ошибка: {e}")
        return

    cycle_count = 0
    check_interval_minutes = int(os.getenv('CHECK_INTERVAL_MINUTES', '60'))
    check_interval_seconds = check_interval_minutes * 60

    logger.info(f"⏱️ Интервал между проверками: {check_interval_minutes} минут")

    listener_task = asyncio.create_task(bot.ntfy_listener.listen())
    logger.info("🎧 Слушатель команд запущен")

    try:
        while True:
            try:
                await bot.run_cycle()
                cycle_count += 1

                logger.info(f"⏳ Следующий цикл через {check_interval_minutes} минут (#{cycle_count})")
                await asyncio.sleep(check_interval_seconds)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"❌ Ошибка: {e}")
                await asyncio.sleep(60)
    finally:
        listener_task.cancel()
        try:
            await listener_task
        except asyncio.CancelledError:
            pass

    logger.info("👋 Остановлен")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Остановлен")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
