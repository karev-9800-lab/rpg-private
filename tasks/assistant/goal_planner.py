"""Умный ИИ-планировщик целей: этапы -> задачи -> подзадачи + реальные сроки."""
import re
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class GoalPlanner:
    def __init__(self, ai_engine, task_manager, notify=None):
        self.ai = ai_engine
        self.tm = task_manager
        self.notify = notify or (lambda *a, **k: None)

    @staticmethod
    def _safe_max(dates):
        """max() который не падает на None."""
        dates = [d for d in dates if d]
        return max(dates) if dates else None

    # ─────────── Генерация содержания через ИИ ───────────

    def _stages(self, goal, deadline):
        from prompts import GOAL_STAGES_PROMPT
        prompt = GOAL_STAGES_PROMPT.format(
            goal=goal,
            today=datetime.now().strftime('%d.%m.%Y'),
            deadline=deadline.strftime('%d.%m.%Y') if deadline else 'не указан')
        self.notify("🧠 Думаю над этапами цели...")
        resp = self.ai.chat(
            "Ты — стратегический планировщик. Отвечай ТОЛЬКО JSON на русском.",
            prompt, temperature=0.4, max_tokens=512, model=self.ai.fast_model)
        stages = self.ai.parse_json(resp)
        return stages if isinstance(stages, list) else []

    def _tasks(self, goal, stage):
        from prompts import GOAL_TASKS_PROMPT
        prompt = GOAL_TASKS_PROMPT.format(
            goal=goal,
            stage=stage.get('title', ''),
            stage_desc=stage.get('description', ''))
        self.notify(f"📝 Планирую этап: {str(stage.get('title', ''))[:40]}...")
        resp = self.ai.chat(
            "Ты — практичный планировщик. Отвечай ТОЛЬКО JSON на русском.",
            prompt, temperature=0.4, max_tokens=768, model=self.ai.fast_model)
        tasks = self.ai.parse_json(resp)
        return tasks if isinstance(tasks, list) else []

    # ─────────── Расчёт реальных сроков (код, не ИИ) ───────────

    def _schedule(self, leaves, hours_per_day, deadline):
        """Раскладывает leaf-задачи по дням с лимитом часов в день."""
        day = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0) + timedelta(days=1)
        used = 0.0
        for item in leaves:
            h = float(item.get('hours') or 1)
            if used + h > hours_per_day and used > 0:
                day += timedelta(days=1)
                used = 0.0
            item['due'] = day
            used += h
        finish = self._safe_max([i.get('due') for i in leaves]) or day
        total_hours = sum(float(i.get('hours') or 1) for i in leaves)
        days_needed = max(1, (finish - datetime.now()).days)
        overrun = bool(deadline) and finish.date() > deadline.date()
        return finish, total_hours, days_needed, overrun

    @staticmethod
    def _propagate_dates(stages_data):
        """Прокидывает даты вверх: подзадача -> задача -> этап."""
        for st in stages_data:
            for item in st['items']:
                if item.get('subtasks'):
                    item['due'] = GoalPlanner._safe_max(
                        [s.get('due') for s in item['subtasks']]) or item.get('due')
            st['due'] = GoalPlanner._safe_max([t.get('due') for t in st['items']])

    # ─────────── Создание в CalDAV ───────────

    def _create(self, goal, stages_data, calendar_name):
        created = 0
        goal_uid = self.tm.create_task(
            title=f"🎯 ЦЕЛЬ: {goal}",
            description="Тип: Основная цель (ИИ-план)",
            priority=1, calendar_name=calendar_name)
        if not goal_uid:
            return 0
        created += 1

        for st in stages_data:
            stage_uid = self.tm.create_task(
                title=f"📌 {st['title']}",
                description=st.get('description', ''),
                due_date=st.get('due'), priority=3,
                calendar_name=calendar_name, parent_uid=goal_uid)
            if not stage_uid:
                continue
            created += 1

            for task in st['items']:
                # Сначала подзадачи
                for sub in task.get('subtasks', []):
                    su = self.tm.create_task(
                        title=sub['title'],
                        description=f"⏱ Оценка: {sub['hours']} ч",
                        due_date=sub.get('due'), priority=5,
                        calendar_name=calendar_name)
                    if su:
                        created += 1
                # Затем сама задача (due = максимум подзадач)
                tu = self.tm.create_task(
                    title=task['title'],
                    description=f"⏱ Оценка: {task['hours']} ч",
                    due_date=task.get('due'), priority=5,
                    calendar_name=calendar_name, parent_uid=stage_uid)
                if tu:
                    created += 1
        return created

    # ─────────── Главный метод ───────────

    def plan(self, goal, deadline=None, calendar_name="задачи",
             hours_per_day=4.0, command=""):
        m = re.search(r'по\s+(\d+(?:[.,]\d+)?)\s*час', command or "")
        if m:
            hours_per_day = float(m.group(1).replace(',', '.'))

        stages = self._stages(goal, deadline)
        if not stages:
            return "❌ Не удалось разбить цель на этапы. Повтори позже."

        stages_data = []
        leaves = []
        for st in stages[:5]:
            tasks = self._tasks(goal, st)
            items = []
            for t in tasks[:4]:
                hours = min(float(t.get('hours') or 1), 4.0)
                subs = t.get('subtasks') or []
                item = {'title': t.get('title', 'Задача'), 'hours': hours,
                        'subtasks': [], 'due': None}
                if subs:
                    for s in subs[:3]:
                        sub_item = {'title': s.get('title', 'Шаг'),
                                    'hours': min(float(s.get('hours') or 0.5), 4.0),
                                    'due': None}
                        item['subtasks'].append(sub_item)
                        leaves.append(sub_item)
                else:
                    leaves.append(item)
                items.append(item)
            stages_data.append({'title': st.get('title', 'Этап'),
                                'description': st.get('description', ''),
                                'items': items, 'due': None})

        if not leaves:
            return "❌ ИИ не предложил задачи по этапам."

        finish, total_hours, days_needed, overrun = self._schedule(
            leaves, hours_per_day, deadline)

        # 🆕 Прокидываем даты вверх — больше никаких None в max()
        self._propagate_dates(stages_data)

        warn = ""
        if overrun:
            warn = (f"\n⚠️ ВНИМАНИЕ: при {hours_per_day} ч/день цель займёт "
                    f"{days_needed} дн и завершится {finish.strftime('%d.%m')}, "
                    f"а дедлайн {deadline.strftime('%d.%m')}. "
                    f"Либо сдвинь срок, либо увеличь часы (напиши «по N часов в день»).")

        self.notify("📦 Создаю задачи в Nextcloud...")
        created = self._create(goal, stages_data, calendar_name)

        lines = [f"🎯 ЦЕЛЬ: {goal}",
                 f"⏱ Объём: {total_hours:.1f} ч при {hours_per_day} ч/день",
                 f"📅 Старт: {datetime.now().strftime('%d.%m')}, "
                 f"финиш: {finish.strftime('%d.%m')} ({days_needed} дн)",
                 f"📊 Создано задач: {created}", ""]
        for i, st in enumerate(stages_data, 1):
            st_due = st.get('due')
            lines.append(f"{i}. {st['title']}"
                         + (f" (до {st_due.strftime('%d.%m')})" if st_due else ""))
            for t in st['items']:
                lines.append(f"   • {t['title']} — {t['hours']} ч"
                             + (f", до {t['due'].strftime('%d.%m')}" if t.get('due') else ""))
                for s in t['subtasks']:
                    lines.append(f"      - {s['title']} — {s['hours']} ч"
                                 + (f", до {s['due'].strftime('%d.%m')}" if s.get('due') else ""))

        return "\n".join(lines) + warn
