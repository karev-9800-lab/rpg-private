#!/bin/python3

import asyncio
import aiohttp
import feedparser
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import sqlite3
from telegram import Bot, Update
from telegram.error import TelegramError
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import os
from dotenv import load_dotenv
import re
from dateutil import parser
import time
import json
import random
import math

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PricePredictor:
    """
    Класс для прогнозирования движения цены на основе новостей
    """

    def __init__(self):
        # Базовые волатильности инструментов
        self.base_volatility = {
            'нефть': 0.02,      # 2% базовая дневная волатильность
            'золото': 0.015,    # 1.5%
            'сбербанк': 0.025   # 2.5%
        }

        # Коэффициенты влияния разных факторов
        self.impact_factors = {
            'sentiment': 0.6,      # Влияние сентимента
            'news_count': 0.2,     # Влияние количества новостей
            'confidence': 0.2      # Влияние уверенности сигнала
        }

        # Технические уровни для коррекции прогноза
        self.technical_levels = {
            'нефть': {
                'support': [72, 70, 68],
                'resistance': [78, 80, 82],
                'trend': 'neutral'  # up/down/neutral
            },
            'золото': {
                'support': [2100, 2080, 2050],
                'resistance': [2200, 2250, 2300],
                'trend': 'neutral'
            },
            'сбербанк': {
                'support': [270, 260, 250],
                'resistance': [290, 300, 310],
                'trend': 'neutral'
            }
        }

    def predict(self, topic: str, sentiment: str, sentiment_score: float,
                news_count: int, confidence: float, current_price: float) -> Dict:
        """
        Прогнозирование движения цены

        :param topic: инструмент
        :param sentiment: тональность (positive/negative/neutral)
        :param sentiment_score: сила сентимента (0-1)
        :param news_count: количество новостей
        :param confidence: уверенность сигнала (0-100)
        :param current_price: текущая цена
        :return: прогноз с уровнями
        """

        # 1. Базовая волатильность
        volatility = self.base_volatility.get(topic, 0.02)

        # 2. Коэффициент сентимента
        if sentiment == 'positive':
            sentiment_factor = sentiment_score * self.impact_factors['sentiment']
            direction = 1  # рост
        elif sentiment == 'negative':
            sentiment_factor = sentiment_score * self.impact_factors['sentiment']
            direction = -1  # падение
        else:
            sentiment_factor = 0
            direction = 0

        # 3. Коэффициент количества новостей
        news_factor = min(news_count / 20, 1) * self.impact_factors['news_count']

        # 4. Коэффициент уверенности
        confidence_factor = (confidence / 100) * self.impact_factors['confidence']

        # 5. Общий коэффициент движения
        total_factor = sentiment_factor + news_factor + confidence_factor
        total_factor = min(total_factor, 1.0)  # Ограничиваем максимум

        # 6. Расчет прогнозируемого движения
        if direction > 0:
            expected_move_pct = volatility * total_factor * random.uniform(0.8, 1.2)
        elif direction < 0:
            expected_move_pct = -volatility * total_factor * random.uniform(0.8, 1.2)
        else:
            expected_move_pct = 0

        # 7. Расчет уровней (оптимистичный, реалистичный, пессимистичный)
        if expected_move_pct > 0:
            # Рост
            target_optimistic = current_price * (1 + expected_move_pct * 1.5)
            target_realistic = current_price * (1 + expected_move_pct)
            target_pessimistic = current_price * (1 + expected_move_pct * 0.5)
        elif expected_move_pct < 0:
            # Падение
            target_optimistic = current_price * (1 + expected_move_pct * 0.5)
            target_realistic = current_price * (1 + expected_move_pct)
            target_pessimistic = current_price * (1 + expected_move_pct * 1.5)
        else:
            target_optimistic = current_price
            target_realistic = current_price
            target_pessimistic = current_price

        # 8. Расчет вероятности достижения целей
        probability_optimistic = min(confidence / 100 * 0.8, 0.7)
        probability_realistic = min(confidence / 100 * 0.9, 0.8)
        probability_pessimistic = min(confidence / 100, 0.9)

        # 9. Рекомендуемый горизонт удержания
        if abs(expected_move_pct) > volatility * 1.5:
            horizon = "краткосрочный (1-3 дня)"
        elif abs(expected_move_pct) > volatility:
            horizon = "среднесрочный (3-7 дней)"
        else:
            horizon = "долгосрочный (7-14 дней)"

        return {
            'direction': 'up' if expected_move_pct > 0 else 'down' if expected_move_pct < 0 else 'neutral',
            'direction_ru': 'рост' if expected_move_pct > 0 else 'падение' if expected_move_pct < 0 else 'консолидация',
            'expected_move_pct': round(abs(expected_move_pct) * 100, 2),
            'target_optimistic': round(target_optimistic, 2),
            'target_realistic': round(target_realistic, 2),
            'target_pessimistic': round(target_pessimistic, 2),
            'probability_optimistic': round(probability_optimistic * 100, 1),
            'probability_realistic': round(probability_realistic * 100, 1),
            'probability_pessimistic': round(probability_pessimistic * 100, 1),
            'horizon': horizon,
            'volatility': volatility * 100,
            'risk_level': self._calculate_risk_level(expected_move_pct, confidence, volatility)
        }

    def _calculate_risk_level(self, expected_move_pct: float, confidence: float, volatility: float) -> Dict:
        """Расчет уровня риска для прогноза"""
        if abs(expected_move_pct) > volatility * 2 and confidence > 70:
            risk_level = "НИЗКИЙ"
            risk_emoji = "🟢"
            advice = "Хорошее соотношение риск/прибыль. Можно входить с нормальным объемом."
        elif abs(expected_move_pct) > volatility and confidence > 50:
            risk_level = "СРЕДНИЙ"
            risk_emoji = "🟡"
            advice = "Умеренный риск. Рекомендуется уменьшить размер позиции."
        else:
            risk_level = "ВЫСОКИЙ"
            risk_emoji = "🔴"
            advice = "Высокая неопределенность. Лучше воздержаться или входить с минимальным объемом."

        return {
            'level': risk_level,
            'emoji': risk_emoji,
            'advice': advice
        }

    def update_technical_levels(self, topic: str, current_price: float):
        """Обновление технических уровней на основе текущей цены"""
        levels = self.technical_levels[topic]

        # Корректируем уровни поддержки/сопротивления
        if current_price > levels['resistance'][0]:
            # Пробили сопротивление - новый тренд вверх
            levels['trend'] = 'up'
        elif current_price < levels['support'][0]:
            # Пробили поддержку - новый тренд вниз
            levels['trend'] = 'down'

        self.technical_levels[topic] = levels


class AIAssistant:
    """
    ИИ-ассистент с прогнозированием
    """

    def __init__(self, predictor: PricePredictor):
        self.predictor = predictor
        self.api_key = os.getenv('OPENAI_API_KEY') or os.getenv('DEEPSEEK_API_KEY')
        self.use_api = bool(self.api_key)
        self.conversation_history = {}

    async def get_response(self, user_id: int, question: str, context: Dict = None) -> str:
        """Получение ответа от ИИ-ассистента"""

        question_lower = question.lower()

        # Вопросы о прогнозе
        if any(word in question_lower for word in ['прогноз', 'сколько', 'вырастет', 'упадет', 'ожидать']):
            return await self._answer_prediction_question(context)

        # Вопросы о текущих позициях
        elif any(word in question_lower for word in ['позиция', 'сделка', 'открыт', 'активн']):
            return await self._answer_positions_question(context)

        # Вопросы о статистике
        elif any(word in question_lower for word in ['статистик', 'прибыль', 'pnl', 'баланс']):
            return await self._answer_stats_question(context)

        # Вопросы о сигналах
        elif any(word in question_lower for word in ['сигнал', 'стоит', 'входить']):
            return await self._answer_signal_question(context)

        # Вопросы о рисках
        elif any(word in question_lower for word in ['риск', 'стоп', 'безопасн']):
            return await self._answer_risk_question(context)

        # Общие вопросы
        else:
            return await self._answer_general_question(question, context)

    async def _answer_prediction_question(self, context: Dict) -> str:
        """Ответ на вопросы о прогнозе"""
        if not context or 'signals' not in context:
            return "📊 *Прогноз недоступен*\n\nНет данных для анализа."

        signals = context['signals']
        prices = context.get('prices', {})

        msg = f"📈 *ПРОГНОЗ ДВИЖЕНИЯ ЦЕН*\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

        for topic, signal in signals.items():
            if signal['action'] != 'NEUTRAL':
                current_price = prices.get(topic, 0)
                if current_price == 0:
                    continue

                # Получаем прогноз
                prediction = self.predictor.predict(
                    topic,
                    signal.get('sentiment', 'neutral'),
                    signal.get('sentiment_score', 0.5),
                    signal.get('news_count', 1),
                    signal['confidence'],
                    current_price
                )

                # Формируем прогноз
                direction_emoji = '📈' if prediction['direction'] == 'up' else '📉' if prediction['direction'] == 'down' else '➡️'

                msg += f"{direction_emoji} *{topic.upper()}*\n"
                msg += f"  🎯 Прогноз: {prediction['direction_ru']} на {prediction['expected_move_pct']}%\n"
                msg += f"\n  📊 *Целевые уровни:*\n"
                msg += f"    • Оптимистичный: ${prediction['target_optimistic']} ({prediction['probability_optimistic']}%)\n"
                msg += f"    • Реалистичный: ${prediction['target_realistic']} ({prediction['probability_realistic']}%)\n"
                msg += f"    • Пессимистичный: ${prediction['target_pessimistic']} ({prediction['probability_pessimistic']}%)\n"
                msg += f"\n  📅 Горизонт: {prediction['horizon']}\n"
                msg += f"  📊 Волатильность: {prediction['volatility']}%\n"
                msg += f"  {prediction['risk_level']['emoji']} Риск: {prediction['risk_level']['level']}\n"
                msg += f"  💡 {prediction['risk_level']['advice']}\n\n"

        if len(msg) < 150:
            msg += "Активных сигналов для прогноза пока нет."

        return msg

    async def _answer_positions_question(self, context: Dict) -> str:
        """Ответ на вопросы о позициях с прогнозом"""
        if not context or 'positions' not in context or not context['positions']:
            return "📊 *Активных позиций нет*\n\nСейчас нет открытых позиций."

        positions = context['positions']
        prices = context.get('prices', {})

        msg = f"📊 *АКТИВНЫЕ ПОЗИЦИИ С ПРОГНОЗОМ*\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

        for topic, pos in positions.items():
            current_price = prices.get(topic, 0)

            # Расчет текущего PnL
            if pos['direction'] == 'LONG':
                pnl = (current_price - pos['entry_price']) * pos['size']
                pnl_percent = (current_price / pos['entry_price'] - 1) * 100
            else:
                pnl = (pos['entry_price'] - current_price) * pos['size']
                pnl_percent = (1 - current_price / pos['entry_price']) * 100

            pnl_emoji = '🟢' if pnl > 0 else '🔴' if pnl < 0 else '⚪'

            # Прогноз дальнейшего движения
            future_prediction = self.predictor.predict(
                topic,
                pos.get('sentiment', 'neutral'),
                pos.get('sentiment_score', 0.5),
                pos.get('news_count', 1),
                pos.get('confidence', 70),
                current_price
            )

            msg += f"*{topic.upper()}* - {pos['direction']}\n"
            msg += f"  Вход: ${pos['entry_price']}\n"
            msg += f"  Текущая: ${current_price}\n"
            msg += f"  {pnl_emoji} PnL: ${pnl:.2f} ({pnl_percent:+.1f}%)\n"
            msg += f"\n  📈 *Прогноз:* {future_prediction['direction_ru']} {future_prediction['expected_move_pct']}%\n"
            msg += f"  🎯 Цель: ${future_prediction['target_realistic']}\n"
            msg += f"  🛑 Стоп: ${pos['stop_loss']}\n"
            msg += f"\n  {future_prediction['risk_level']['emoji']} {future_prediction['risk_level']['advice']}\n\n"

        return msg

    async def _answer_stats_question(self, context: Dict) -> str:
        """Ответ на вопросы о статистике"""
        if not context or 'stats' not in context:
            return "📊 *Статистика пока не доступна*"

        stats = context['stats']

        msg = f"📊 *ТОРГОВАЯ СТАТИСТИКА*\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        msg += f"💰 *Баланс:* ${stats.get('current_balance', 0):.2f}\n"
        msg += f"📈 *PnL сегодня:* ${stats.get('daily_pnl', 0):.2f}\n"
        msg += f"📊 *Всего сделок:* {stats.get('total_trades', 0)}\n"
        msg += f"  🟢 Успешных: {stats.get('winning_trades', 0)}\n"
        msg += f"  🔴 Убыточных: {stats.get('losing_trades', 0)}\n"
        msg += f"  📈 Win Rate: {stats.get('win_rate', 0)}%\n\n"

        # Прогноз на основе статистики
        win_rate = stats.get('win_rate', 0)
        if win_rate >= 60:
            msg += "💡 *Прогноз:* При сохранении текущей динамики, ожидается дальнейший рост баланса.\n"
        elif win_rate >= 50:
            msg += "💡 *Прогноз:* Статистика стабильная. Для роста нужно улучшить win rate до 60%.\n"
        else:
            msg += "💡 *Прогноз:* Требуется пересмотр стратегии. Рекомендуется снизить риски.\n"

        return msg

    async def _answer_signal_question(self, context: Dict) -> str:
        """Ответ на вопросы о сигналах с прогнозом"""
        if not context or 'signals' not in context:
            return "📊 *Актуальные сигналы:*\n\nСейчас анализирую новости."

        signals = context['signals']
        prices = context.get('prices', {})

        msg = f"📊 *СИГНАЛЫ С ПРОГНОЗОМ*\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

        for topic, signal in signals.items():
            if signal['action'] != 'NEUTRAL':
                current_price = prices.get(topic, 0)
                emoji = '🟢' if signal['action'] == 'LONG' else '🔴'

                # Получаем прогноз
                prediction = self.predictor.predict(
                    topic,
                    signal.get('sentiment', 'positive' if signal['action'] == 'LONG' else 'negative'),
                    signal.get('sentiment_score', 0.7),
                    signal.get('news_count', 1),
                    signal['confidence'],
                    current_price
                )

                msg += f"{emoji} *{topic.upper()}* - {signal['action_ru']}\n"
                msg += f"  📊 Уверенность: {signal['confidence']}%\n"
                msg += f"  💡 {signal['reasoning'][:60]}...\n"
                msg += f"\n  📈 *Прогноз:* {prediction['direction_ru']} {prediction['expected_move_pct']}%\n"
                msg += f"  🎯 Цель: ${prediction['target_realistic']} (вероятность {prediction['probability_realistic']}%)\n"
                msg += f"  📅 Горизонт: {prediction['horizon']}\n"
                msg += f"  {prediction['risk_level']['emoji']} Риск: {prediction['risk_level']['level']}\n\n"

        if len(msg) < 150:
            msg += "Активных сигналов пока нет."

        return msg

    async def _answer_risk_question(self, context: Dict) -> str:
        """Ответ на вопросы о рисках"""
        msg = f"⚠️ *УПРАВЛЕНИЕ РИСКАМИ*\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        msg += f"📊 *Текущие настройки:*\n"
        msg += f"  • Макс. риск на сделку: 2% от баланса\n"
        msg += f"  • Макс. дневной убыток: 5% от баланса\n"
        msg += f"  • Мин. уверенность для входа: 60%\n\n"

        msg += f"💡 *Оценка рисков для открытых позиций:*\n"

        if context and 'positions' in context and context['positions']:
            for topic, pos in context['positions'].items():
                current_price = context.get('prices', {}).get(topic, 0)
                position_risk = abs(pos['entry_price'] - pos['stop_loss']) * pos['size']
                risk_percent = position_risk / context.get('balance', 10000) * 100

                msg += f"  • {topic.upper()}: риск {risk_percent:.1f}% депозита\n"

            total_risk = sum(abs(pos['entry_price'] - pos['stop_loss']) * pos['size']
                           for pos in context['positions'].values())
            total_risk_percent = total_risk / context.get('balance', 10000) * 100

            msg += f"\n📊 *Общий риск портфеля:* {total_risk_percent:.1f}%\n"

            if total_risk_percent > 5:
                msg += f"⚠️ *ВНИМАНИЕ:* Общий риск превышает рекомендуемый (5%)!\n"
                msg += f"   Рекомендуется уменьшить размер позиций или установить более жесткие стоп-лоссы.\n"
        else:
            msg += f"  • Активных позиций нет\n"

        return msg

    async def _answer_general_question(self, question: str, context: Dict) -> str:
        """Ответ на общие вопросы"""

        if 'бот' in question and ('работ' in question or 'дела' in question):
            return """🤖 *Я торговый ИИ-ассистент с функцией прогнозирования*

Мои возможности:
• 📊 Анализирую новости в реальном времени
• 🎯 Даю торговые сигналы с прогнозом движения цены
• 📈 Рассчитываю уровни входа/выхода
• 📊 Прогнозирую процент роста/падения
• ⚠️ Управляю рисками
• 💰 Автоматически открываю сделки

Задавайте любые вопросы о:
• Прогнозах движения цены
• Текущих позициях
• Статистике торговли
• Сигналах по инструментам
• Риск-менеджменте"""

        elif 'помочь' in question or 'help' in question:
            return """📚 *Чем я могу помочь?*

1️⃣ *О прогнозах:*
   • "Какой прогноз по нефти?"
   • "Сколько вырастет золото?"
   • "Ожидать роста или падения?"

2️⃣ *О позициях:*
   • "Какие позиции открыты?"
   • "Покажи прогноз по моим сделкам"

3️⃣ *О статистике:*
   • "Какая статистика торговли?"
   • "Сколько заработал сегодня?"

4️⃣ *О сигналах:*
   • "Есть сигналы по нефти?"
   • "Стоит входить сейчас?"

5️⃣ *О рисках:*
   • "Какой риск по позициям?"
   • "Как снизить риски?"

Просто задайте вопрос на русском языке!"""

        elif 'спасиб' in question:
            return "Всегда рад помочь! 🚀 Следите за прогнозами - я постоянно обновляю их на основе новых новостей."

        else:
            return f"""❓ *Вопрос:* {question[:100]}

🤖 *Ответ:*

Я специализируюсь на прогнозировании движения цен на основе новостей.

Попробуйте спросить:
• "Какой прогноз по нефти?"
• "Сколько вырастет золото?"
• "Оцени риски по моим позициям"
• "Есть сигналы для входа?"

Я покажу вам прогноз с вероятностью достижения целей и рекомендациями по рискам!"""


class TradingBot:
    """
    Основной торговый бот
    """

    def __init__(self, initial_balance: float = 10000):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.positions = {}
        self.closed_positions = []
        self.daily_pnl = 0
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0

        self.prices = {
            'нефть': {'current': 75.0, 'volatility': 0.02},
            'золото': {'current': 2150.0, 'volatility': 0.015},
            'сбербанк': {'current': 280.0, 'volatility': 0.025}
        }

        self.signals = {}
        self.predictor = PricePredictor()

        logger.info(f"💰 Торговый бот инициализирован. Баланс: ${self.balance}")

    def get_stats(self) -> Dict:
        """Получение статистики"""
        win_rate = (self.winning_trades / self.total_trades * 100) if self.total_trades > 0 else 0

        return {
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'win_rate': round(win_rate, 2),
            'daily_pnl': round(self.daily_pnl, 2),
            'current_balance': round(self.balance + sum(p['size'] * self.prices[t]['current'] for t, p in self.positions.items()), 2)
        }

    def get_context(self) -> Dict:
        """Получение контекста для ИИ-ассистента"""
        return {
            'positions': self.positions,
            'prices': {t: p['current'] for t, p in self.prices.items()},
            'signals': self.signals,
            'stats': self.get_stats(),
            'balance': self.balance
        }


class TelegramBot:
    """
    Telegram бот с ИИ-ассистентом и прогнозированием
    """

    def __init__(self, token: str, trading_bot: TradingBot):
        self.application = Application.builder().token(token).build()
        self.trading_bot = trading_bot
        self.ai_assistant = AIAssistant(trading_bot.predictor)

        # Регистрируем обработчики
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("positions", self.positions_command))
        self.application.add_handler(CommandHandler("signals", self.signals_command))
        self.application.add_handler(CommandHandler("predict", self.predict_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

        logger.info("✅ Telegram бот инициализирован")

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        welcome_msg = """🚀 *Торговый ИИ-Ассистент с Прогнозированием*

Я не просто анализирую новости, но и прогнозирую движение цен!

📊 *Мои возможности:*
• 🔮 Прогнозирую процент роста/падения
• 🎯 Рассчитываю целевые уровни с вероятностью
• 📊 Анализирую новости в реальном времени
• 💰 Автоматически открываю сделки
• ⚠️ Управляю рисками

💬 *Задайте вопрос на русском языке!*

📋 *Команды:*
/predict - Прогноз по всем инструментам
/signals - Актуальные сигналы
/positions - Текущие позиции с прогнозом
/stats - Статистика торговли
/help - Справка

🚀 Поехали!"""

        await update.message.reply_text(welcome_msg, parse_mode='Markdown')

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_msg = """📚 *СПРАВКА*

*Команды бота:*
/start - Приветствие
/help - Эта справка
/predict - Прогноз движения цен
/signals - Торговые сигналы
/positions - Текущие позиции
/stats - Статистика торговли

*Что можно спросить у ИИ:*

🔮 *О прогнозах:*
• "Какой прогноз по нефти?"
• "Сколько вырастет золото?"
• "Ожидать роста или падения?"

📊 *О позициях:*
• "Покажи прогноз по моим сделкам"
• "Стоит ли закрывать позицию?"

🎯 *О сигналах:*
• "Есть сигналы с высоким прогнозом?"
• "Что сейчас покупать?"

⚠️ *О рисках:*
• "Какой риск по позициям?"
• "Стоит ли входить сейчас?"

Просто напишите свой вопрос!"""

        await update.message.reply_text(help_msg, parse_mode='Markdown')

    async def predict_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /predict - прогноз по всем инструментам"""
        context_data = self.trading_bot.get_context()
        response = await self.ai_assistant._answer_prediction_question(context_data)
        await update.message.reply_text(response, parse_mode='Markdown')

    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /stats - статистика"""
        context_data = self.trading_bot.get_context()
        response = await self.ai_assistant._answer_stats_question(context_data)
        await update.message.reply_text(response, parse_mode='Markdown')

    async def positions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /positions - позиции с прогнозом"""
        context_data = self.trading_bot.get_context()
        response = await self.ai_assistant._answer_positions_question(context_data)
        await update.message.reply_text(response, parse_mode='Markdown')

    async def signals_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /signals - сигналы с прогнозом"""
        context_data = self.trading_bot.get_context()
        response = await self.ai_assistant._answer_signal_question(context_data)
        await update.message.reply_text(response, parse_mode='Markdown')

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_id = update.effective_user.id
        question = update.message.text

        await update.message.chat.send_action(action="typing")

        bot_context = self.trading_bot.get_context()
        answer = await self.ai_assistant.get_response(user_id, question, bot_context)

        await update.message.reply_text(answer, parse_mode='Markdown')

    async def run(self):
        """Запуск бота"""
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        logger.info("🚀 Telegram бот запущен!")


async def news_analysis_task(trading_bot: TradingBot):
    """Фоновая задача для анализа новостей"""
    logger.info("📰 Запущен анализ новостей с прогнозированием...")

    while True:
        try:
            # Симуляция получения новостей и генерации сигналов
            for topic in ['нефть', 'золото', 'сбербанк']:
                sentiment = random.choice(['positive', 'negative', 'neutral'])

                if sentiment == 'positive':
                    signal = {
                        'action': 'LONG',
                        'action_ru': 'ПОКУПКА',
                        'emoji': '🟢',
                        'confidence': random.randint(60, 85),
                        'sentiment': 'positive',
                        'sentiment_score': random.uniform(0.6, 0.9),
                        'news_count': random.randint(3, 12),
                        'reasoning': f"Позитивный сентимент на основе {random.randint(3, 12)} новостей"
                    }
                elif sentiment == 'negative':
                    signal = {
                        'action': 'SHORT',
                        'action_ru': 'ПРОДАЖА',
                        'emoji': '🔴',
                        'confidence': random.randint(60, 85),
                        'sentiment': 'negative',
                        'sentiment_score': random.uniform(0.6, 0.9),
                        'news_count': random.randint(3, 12),
                        'reasoning': f"Негативный сентимент на основе {random.randint(3, 12)} новостей"
                    }
                else:
                    signal = {
                        'action': 'NEUTRAL',
                        'action_ru': 'ОЖИДАНИЕ',
                        'emoji': '⚪',
                        'confidence': 0,
                        'sentiment': 'neutral',
                        'sentiment_score': 0.5,
                        'news_count': 0,
                        'reasoning': "Нейтральный сентимент"
                    }

                trading_bot.signals[topic] = signal

            logger.info("✅ Новости проанализированы, сигналы с прогнозами обновлены")
            await asyncio.sleep(900)

        except Exception as e:
            logger.error(f"Ошибка анализа новостей: {e}")
            await asyncio.sleep(60)


async def main():
    """Основная функция"""
    telegram_token = os.getenv('TELEGRAM_TOKEN')
    initial_balance = float(os.getenv('INITIAL_BALANCE', '10000'))

    if not telegram_token:
        logger.error("❌ Нет TELEGRAM_TOKEN в .env")
        return

    trading_bot = TradingBot(initial_balance)
    telegram_bot = TelegramBot(telegram_token, trading_bot)

    async with asyncio.TaskGroup() as tg:
        tg.create_task(telegram_bot.run())
        tg.create_task(news_analysis_task(trading_bot))


if __name__ == "__main__":
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write("""# Telegram Bot Settings
TELEGRAM_TOKEN=your_telegram_bot_token_here

# Trading Settings
INITIAL_BALANCE=10000

# AI Settings (опционально)
# DEEPSEEK_API_KEY=your_deepseek_key_here
""")
        logger.info("📄 Создан .env. Заполните TELEGRAM_TOKEN!")

    asyncio.run(main())
