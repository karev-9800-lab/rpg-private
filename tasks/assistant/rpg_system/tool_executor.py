"""Исполнитель tool-calls: парсит JSON из ответа brain, валидирует, исполняет."""
import re
import json
import logging
from . import tools

log = logging.getLogger("executor")

TOOL_CALL_RE = re.compile(r'\{"tool"\s*:\s*"[^"]+"\s*,\s*"args"\s*:\s*\{[^}]*\}\}', re.DOTALL)

def parse_tool_calls(text):
    """Извлекает JSON tool_calls из текста."""
    matches = TOOL_CALL_RE.findall(text)
    calls = []
    for m in matches:
        try:
            d = json.loads(m)
            if "tool" in d and "args" in d:
                calls.append(d)
        except:
            pass
    return calls

def execute_tool_call(call):
    """Исполняет один tool_call."""
    tool_name = call.get("tool")
    args = call.get("args", {})
    if tool_name not in tools.TOOLS:
        return {"error": f"неизвестный инструмент: {tool_name}"}
    tool_def = tools.TOOLS[tool_name]
    func = tool_def["func"]
    try:
        result = func(**args)
        log.info("🔧 %s → %s", tool_name, result)
        return result
    except Exception as e:
        log.error("tool %s error: %s", tool_name, e)
        return {"error": str(e)}

def process_brain_response(text):
    """Парсит tool_calls, исполняет, возвращает (очищенный_текст, результаты)."""
    calls = parse_tool_calls(text)
    if not calls:
        return text, []
    results = []
    for call in calls:
        r = execute_tool_call(call)
        results.append({"tool": call["tool"], "args": call["args"], "result": r})
    # Убираем JSON из текста (оставляем только человеческую часть)
    clean = TOOL_CALL_RE.sub("", text).strip()
    return clean, results
