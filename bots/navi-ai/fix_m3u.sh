#!/bin/bash
# Исправляет пути в m3u: находит реальный путь каждого трека
# и переписывает на контейнерный /music/...

MUSIC="/home/karev/docker/nc/data/prrt/files/archive/Музыка"

# Обрабатываем все m3u в playlists (или передай конкретный файл аргументом)
if [ -n "$1" ]; then
    FILES="$1"
else
    FILES="$MUSIC/playlists/"*.m3u
fi

for M3U in $FILES; do
    [ -f "$M3U" ] || continue
    echo "🔧 Обрабатываю: $M3U"
    TMP="$M3U.new"
    : > "$TMP"
    fixed=0
    notfound=0

    while IFS= read -r line; do
        # Комментарии и пустые строки оставляем как есть
        if [[ "$line" =~ ^# ]] || [[ -z "${line// }" ]]; then
            echo "$line" >> "$TMP"
            continue
        fi

        # Очищаем мусор в начале (дефисы, пробелы)
        clean=$(echo "$line" | sed 's/^[-[:space:]]*//')

        # Ищем реальный путь трека
        real=$(find "$MUSIC" -type f -name "$clean" 2>/dev/null | head -1)

        if [ -n "$real" ]; then
            rel="${real#$MUSIC}"
            echo "/music$rel" >> "$TMP"
            fixed=$((fixed+1))
        else
            echo "# NOT FOUND: $clean" >> "$TMP"
            notfound=$((notfound+1))
        fi
    done < "$M3U"

    mv "$TMP" "$M3U"
    echo "   ✅ Исправлено: $fixed, ❌ Не найдено: $notfound"
done
