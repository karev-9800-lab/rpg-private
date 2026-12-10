# Telegram setup for Qwen v9.1

1. Open `@BotFather`, create a bot with `/newbot`, and copy its token.
2. Copy `outputs/qwen_v9_telegram.env.example` to `runtime/qwen_v9_telegram.env`.
3. Put the token after `TELEGRAM_BOT_TOKEN=`. Do not publish or commit this file.
4. Open the new bot and send it `/start` once.
5. Leave `TELEGRAM_CHAT_ID=` empty: Qwen v9.1 will discover the latest chat automatically when it has a signal to deliver.

The service only sends signals. It has no exchange keys and cannot place orders.
