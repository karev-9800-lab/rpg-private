"""ИИ-анализатор целей: 2-уровневая декомпозиция."""
import logging
import uuid
import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)


class GoalAnalyzer:
    GOAL_TRIGGER = "Основная задача"
    SUBTASK_REF = "Подзадача для:"
    STEP_REF = "Шаг для:"

    def __init__(self, ai_analyst, caldav_client):
        self.ai = ai_analyst
        self.client = caldav_client

    @staticmethod
    def _escape_ics_text(text: str) -> str:
        """Экранирует текст для ICS формата."""
        if not text:
            return ""
        text = text.replace('\\', '\\\\')
        text = text.replace(';', '\\;')
        text = text.replace(',', '\\,')
        text = text.replace('\n', '\\n')
        text = text.replace('\r', '')
        return text

    def find_goals(self, calendar) -> List[Dict]:
        """Находит задачи с 'Основная задача' в описании."""
        import vobject
        goals = []
        try:
            todos = calendar.todos(include_completed=False)
            logger.info(f"📋 Проверяю {len(todos)} задач...")
            
            for todo in todos:
                try:
                    cal = vobject.readOne(todo.data)
                    if not hasattr(cal, 'vtodo'):
                        continue
                    vtodo = cal.vtodo

                    title = str(vtodo.summary.value) if hasattr(vtodo, 'summary') else ""
                    description = ""
                    if hasattr(vtodo, 'description') and vtodo.description.value:
                        description = str(vtodo.description.value)

                    desc_normalized = ' '.join(description.lower().split())
                    
                    if self.GOAL_TRIGGER.lower() not in desc_normalized:
                        continue

                    uid = str(vtodo.uid.value) if hasattr(vtodo, 'uid') else ""

                    if self._has_subtasks(calendar, title):
                        logger.info(f"⏭ Цель уже разбита: {title[:50]}")
                        continue

                    goals.append({
                        'uid': uid,
                        'title': title,
                        'description': description,
                    })
                    logger.info(f"🎯 Найдена цель: {title[:60]}")
                except Exception as e:
                    logger.debug(f"Ошибка парсинга: {e}")
                    continue
        except Exception as e:
            logger.error(f"Ошибка чтения календаря: {e}")

        logger.info(f"🎯 Итого целей найдено: {len(goals)}")
        return goals

    def _has_subtasks(self, calendar, goal_title: str) -> bool:
        """Проверяет, существуют ли подзадачи для этой цели."""
        import vobject
        try:
            todos = calendar.todos(include_completed=True)
            for todo in todos:
                try:
                    cal = vobject.readOne(todo.data)
                    if not hasattr(cal, 'vtodo'):
                        continue
                    vtodo = cal.vtodo
                    desc = ""
                    if hasattr(vtodo, 'description') and vtodo.description.value:
                        desc = str(vtodo.description.value)
                    if self.SUBTASK_REF in desc and goal_title in desc:
                        return True
                except Exception:
                    continue
        except Exception:
            pass
        return False

    def decompose_goal(self, goal: Dict) -> List[Dict]:
        """Отправляет цель в ИИ и получает 2-уровневую структуру."""
        from .ai_prompts import GOAL_SYSTEM_PROMPT, GOAL_DECOMPOSE_PROMPT

        user_prompt = GOAL_DECOMPOSE_PROMPT.format(
            title=goal['title'],
            description=goal['description']
        )

        response = self.ai._call_ollama(
            GOAL_SYSTEM_PROMPT, user_prompt,
            temperature=0.5, max_tokens=2048
        )

        if not response:
            logger.error(f"ИИ не смог декомпозировать: {goal['title'][:40]}")
            return []

        subtasks = self._parse_subtasks(response)
        total_steps = sum(len(st.get('steps', [])) for st in subtasks)
        logger.info(f"   📝 ИИ предложил {len(subtasks)} подзадач с {total_steps} шагами")
        return subtasks

    def _parse_subtasks(self, response: str) -> List[Dict]:
        """Парсит ответ ИИ с 2 уровнями: подзадачи + шаги."""
        # Попытка 1: JSON (основной формат)
        try:
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?', '', cleaned)
            cleaned = re.sub(r'```$', '', cleaned)
            cleaned = cleaned.strip()
            
            json_match = re.search(r'\[.*\]', cleaned, re.DOTALL)
            if json_match:
                items = json.loads(json_match.group())
                subtasks = []
                for item in items:
                    steps = []
                    for step in item.get('steps', []):
                        if isinstance(step, dict) and step.get('title'):
                            steps.append({
                                'title': str(step.get('title', '')).strip(),
                                'description': str(step.get('description', '')).strip(),
                            })
                    
                    subtasks.append({
                        'title': str(item.get('title', '')).strip(),
                        'description': str(item.get('description', '')).strip(),
                        'priority': self._normalize_priority(
                            str(item.get('priority', 'medium')).strip().lower()
                        ),
                        'steps': steps,
                    })
                return [s for s in subtasks if s['title']][:5]
        except (json.JSONDecodeError, AttributeError) as e:
            logger.warning(f"⚠️ JSON parse failed: {e}")

        # Попытка 2: плоский список (fallback)
        logger.info("   ⚠️ Fallback: парсинг как плоский список")
        subtasks = []
        lines = response.strip().split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            line = re.sub(r'^\d+[\.\)\-]\s*', '', line).strip()
            if not line:
                continue

            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 1 and parts[0]:
                subtasks.append({
                    'title': parts[0],
                    'description': parts[1] if len(parts) > 1 else "",
                    'priority': self._normalize_priority(
                        parts[2] if len(parts) > 2 else 'medium'
                    ),
                    'steps': [],
                })
        return subtasks[:5]

    @staticmethod
    def _normalize_priority(p: str) -> str:
        p = p.lower().strip()
        if p in ('high', 'высокий', '🔴'):
            return 'high'
        elif p in ('low', 'низкий', '🟢'):
            return 'low'
        return 'medium'

    def create_subtasks(self, calendar, goal: Dict, subtasks: List[Dict]) -> int:
        """Создаёт 2-уровневую иерархию подзадач без префиксов."""
        created = 0
        base_date = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
        current_day = 0

        for subtask_idx, st in enumerate(subtasks):
            current_day += 1
            
            # === Уровень 1: Подзадача ===
            subtask_uuid = str(uuid.uuid4())
            subtask_due = base_date + timedelta(days=current_day)
            subtask_due_str = subtask_due.strftime("%Y%m%dT%H%M%S")

            subtask_title = st['title']
            subtask_title_esc = self._escape_ics_text(subtask_title)
            goal_title_esc = self._escape_ics_text(goal['title'])
            subtask_desc_esc = self._escape_ics_text(st['description'])
            
            if subtask_desc_esc:
                subtask_desc = f"{self.SUBTASK_REF} {goal_title_esc}\\n\\n{subtask_desc_esc}"
            else:
                subtask_desc = f"{self.SUBTASK_REF} {goal_title_esc}"

            priority_map = {'high': 1, 'medium': 5, 'low': 9}
            priority = priority_map.get(st['priority'], 5)

            ics_data = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//RPG Goal Analyzer//RU
BEGIN:VTODO
UID:{subtask_uuid}
SUMMARY:{subtask_title_esc}
DESCRIPTION:{subtask_desc}
STATUS:NEEDS-ACTION
DUE;VALUE=DATE-TIME:{subtask_due_str}
PRIORITY:{priority}
RELATED-TO:{goal['uid']}
END:VTODO
END:VCALENDAR"""

            try:
                calendar.save_event(ics_data)
                created += 1
                logger.info(f"   ✅ Подзадача: {subtask_title[:60]}")
            except Exception as e:
                logger.error(f"   ❌ Ошибка создания подзадачи: {e}")
                continue

            # === Уровень 2: Шаги внутри подзадачи ===
            for step_idx, step in enumerate(st.get('steps', [])):
                current_day += 1
                step_uuid = str(uuid.uuid4())
                step_due = base_date + timedelta(days=current_day)
                step_due_str = step_due.strftime("%Y%m%dT%H%M%S")

                step_title = step['title']
                step_title_esc = self._escape_ics_text(step_title)
                subtask_title_plain = self._escape_ics_text(st['title'])
                step_desc_esc = self._escape_ics_text(step['description'])
                
                if step_desc_esc:
                    step_desc = (f"{self.STEP_REF} {subtask_title_plain}\\n"
                                f"{self.SUBTASK_REF} {goal_title_esc}\\n\\n"
                                f"{step_desc_esc}")
                else:
                    step_desc = (f"{self.STEP_REF} {subtask_title_plain}\\n"
                                f"{self.SUBTASK_REF} {goal_title_esc}")

                step_ics = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//RPG Goal Analyzer//RU
BEGIN:VTODO
UID:{step_uuid}
SUMMARY:{step_title_esc}
DESCRIPTION:{step_desc}
STATUS:NEEDS-ACTION
DUE;VALUE=DATE-TIME:{step_due_str}
PRIORITY:5
RELATED-TO:{subtask_uuid}
END:VTODO
END:VCALENDAR"""

                try:
                    calendar.save_event(step_ics)
                    created += 1
                    logger.info(f"      ├── Шаг: {step['title'][:50]}")
                except Exception as e:
                    logger.error(f"      ├── Ошибка шага: {e}")
                    continue

        return created

    def analyze_and_decompose(self, calendar) -> Tuple[int, int]:
        """Полный цикл с 2-уровневой декомпозицией."""
        goals = self.find_goals(calendar)

        if not goals:
            logger.info("🎯 Целей с триггером 'Основная задача' не найдено")
            return 0, 0

        total_goals = len(goals)
        total_tasks = 0

        for goal in goals:
            logger.info(f"\n🧠 Декомпозиция: {goal['title'][:60]}")
            subtasks = self.decompose_goal(goal)

            if subtasks:
                created = self.create_subtasks(calendar, goal, subtasks)
                total_tasks += created
            else:
                logger.warning(f"⚠️ ИИ не предложил подзадач для: {goal['title'][:40]}")

        logger.info(f"\n📊 ИТОГО: {total_goals} целей → {total_tasks} задач (подзадачи + шаги)")
        return total_goals, total_tasks
