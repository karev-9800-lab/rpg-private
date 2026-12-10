#!/usr/bin/env python3
"""Тестовый запуск одной итерации бота"""
import asyncio
import sys
sys.path.insert(0, '/app')

from trading_bot import TradingBot

async def test():
    print("🧪 Запуск одиночного теста...")
    print("=" * 60)

    # Создаём бота
    bot = TradingBot(10000)

    # Запускаем один цикл
    signals = await bot.run_cycle()

    print("\n" + "=" * 60)
    print("📊 РЕЗУЛЬТАТЫ ТЕСТА:")
    print("=" * 60)

    for topic, signal in signals.items():
        emoji = "🟢" if signal['action'] == 'LONG' else "🔴" if signal['action'] == 'SHORT' else "⚪"
        print(f"\n{emoji} {topic.upper()}")
        print(f"   Действие: {signal['action']} (уверенность {signal['confidence']}%)")
        print(f"   Цена: ${signal['price']:.4f}")
        print(f"   RSI: {signal['technical']['rsi']:.1f}")
        print(f"   Stochastic: {signal['technical']['stochastic_k']:.1f}")
        print(f"   EMA: {signal['technical']['ema_cross']}")

        if signal.get('reasoning_details'):
            print(f"   Обоснование:")
            for r in signal['reasoning_details'][:3]:
                print(f"     • {r}")

    print("\n" + "=" * 60)
    print("✅ Тест завершён успешно!")

if __name__ == "__main__":
    asyncio.run(test())
