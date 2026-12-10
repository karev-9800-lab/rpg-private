"""Создание целей из шаблонов с учётом контекста."""
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class GoalDecomposer:
    def __init__(self, ai_engine, task_manager):
        self.ai = ai_engine
        self.tm = task_manager

    def create_from_template(self, title, stages, calendar_name="задачи",
                             context=None, original_command=""):
        """Создаёт цель и подзадачи с учётом контекста."""
        from context_extractor import format_context_summary

        context = context or {}
        ctx_summary = format_context_summary(context) if context else ""

        # Описание основной цели
        goal_description = f"Тип: Основная цель\n"
        if original_command:
            goal_description += f"Запрос: {original_command}\n"
        if ctx_summary:
            goal_description += f"\n{ctx_summary}"

        created = 0

        # Основная цель
        goal_uid = self.tm.create_task(
            title=f"🎯 {title}",
            description=goal_description,
            priority=1,
            due_date=context.get('deadline'),
            calendar_name=calendar_name)
        if not goal_uid:
            return {"created": 0}
        created += 1

        # Расчёт длительности
        duration_days = context.get('duration_days') or 30
        stages_count = len(stages)
        if stages_count == 0:
            return {"created": created}

        # Равномерно распределяем дни по этапам
        days_per_stage = max(1, duration_days // stages_count)

        base_date = datetime.now()
        current_offset = 0

        for i, stage in enumerate(stages):
            # Due для этапа — конец его периода
            stage_offset = current_offset + days_per_stage
            stage_due = base_date + timedelta(days=stage_offset)

            # Описание этапа
            stage_desc = stage.get('description', '')
            if context.get('has_course') and i == 0:
                stage_desc += "\n📚 Используй имеющиеся учебные материалы"
            if context.get('level') == 'beginner' and i == 0:
                stage_desc += "\n🌱 Начни с основ, не торопись"
            elif context.get('level') == 'expert' and i == 0:
                stage_desc += "\n⚡ Пропусти базу, переходи к практике"

            stage_uid = self.tm.create_task(
                title=stage['title'],
                description=stage_desc,
                due_date=stage_due,
                priority=stage.get('priority', 5),
                calendar_name=calendar_name,
                parent_uid=goal_uid)

            if not stage_uid:
                continue
            created += 1

            # Шаги внутри этапа
            steps = stage.get('steps', [])
            if steps:
                days_per_step = max(1, days_per_stage // len(steps))
                for j, step in enumerate(steps):
                    step_offset = current_offset + (j + 1) * days_per_step
                    step_due = base_date + timedelta(days=step_offset)

                    step_desc = ''
                    if context.get('budget') and 'бюджет' in step.lower():
                        step_desc = f"💰 Бюджет: {context['budget']} руб"

                    if self.tm.create_task(
                            title=step,
                            description=step_desc,
                            due_date=step_due,
                            priority=5,
                            calendar_name=calendar_name,
                            parent_uid=stage_uid):
                        created += 1

            current_offset = stage_offset

        return {"created": created}
