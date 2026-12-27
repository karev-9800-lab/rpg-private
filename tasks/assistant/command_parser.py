import os
import re
import json
import logging
import psycopg2
from datetime import date
from collections import defaultdict

logger = logging.getLogger(__name__)

CAREER_KEYWORDS = ["career", "interview", "offer", "job", "hh.ru", "upwork", "linkedin"]
FIN_KEYWORDS = ["finance", "money", "budget", "expense", "income", "balance"]

_pending_task = None  # grammar confirmation flow

class CommandParser:
    def __init__(self, ai_engine, task_manager, goal_decomposer, notify):
        self.ai = ai_engine
        self.tm = task_manager
        self.gd = goal_decomposer
        self.send = notify

    def handle(self, message: str): return self._route(message)
    def parse(self, message: str): return self._route(message)
    def parse_and_execute(self, message: str): return self._route(message)

    def _llm_chat(self, system, user, temperature=0.7, max_tokens=1024, model=None):
        from rpg_system.llm import LLM
        if not hasattr(self, "_llm"): self._llm = LLM()
        m = str(model or "")
        if "1.5" in m: role, mm = "reflex", self._llm.reflex
        elif "9" in m or "7" in m or "3.8" in m: role, mm = "brain", self._llm.brain
        else: role, mm = "worker", self._llm.worker
        return self._llm.chat(mm, [{"role": "system", "content": system}, {"role": "user", "content": user}], role=role, max_tokens=max_tokens, temperature=temperature, timeout=900)

    def _route(self, message: str):
        logger.info(f"🔥 ROUTE CALLED: {message[:60]}")
        low = message.lower()
        
        # Grammar confirmation: yes/no after grammar check
        if re.match(r'^\s*(yes|y|yeah|sure|ok)\s*$', low) and _pending_task:
            return self._handle_grammar_confirm(message, use_corrected=True)
        if re.match(r'^\s*(no|n|nope|cancel)\s*$', low) and _pending_task:
            return self._handle_grammar_confirm(message, use_corrected=False)

        # Task creation
        if re.search(r'(create|add|new).{0,40}task', low):
            return self._handle_create_task(message)

        # Task creation - catch broad patterns first
        if re.search(r'(create|add|new|schedule|set up).{0,40}(task|meeting|appointment|event)', low):
            return self._handle_create_task(message)

        # Task confirmation - handle "I confirm", "yes", "do it"
        if re.search(r'^(i confirm|confirm|yes|do it|go ahead|ok)$', low.strip()):
            return self._handle_confirmation(message)

        # Task analysis - deterministic route (Bilingual)
        if re.search(r'(analyze|sort priorities|tasks until|проанализируй|расставь приоритеты|задачи до)', low):
            return self._handle_task_analysis(message)

        # Recurring tasks
        if re.search(r'(create|generate|add).{0,40}task', low) and \
           re.search(r'(daily|every day|every week|every month|ежедневн|каждый день|на\s*\d+\s*(дн|дня|дней|недел|недели|недель|мес|месяц))', low):
            return self._handle_recurring(message)

        if any(k in low for k in CAREER_KEYWORDS):
            return self._handle_career(message)

        if any(k in low for k in FIN_KEYWORDS):
            return self._handle_finance(message)

        return self._handle_chat(message)

    def _handle_recurring(self, message: str):
        return "Recurring task handler (translate as needed)"

    def _handle_career(self, message: str):
        return "Career handler (translate as needed)"

    def _handle_finance(self, message: str):
        return "Finance handler (translate as needed)"

    def _handle_fin_analysis(self):
        return "Financial analysis handler (translate as needed)"

    def _handle_goal_decomposition(self, query: str):
        return "Goal decomposition handler (translate as needed)"

    def _handle_analysis(self, query: str):
        try:
            if self.send:
                self.send("⏳ Analyzing statistics...")
            stats = self.tm.get_stats_summary()
            res = self.ai.chat("Analyst. Briefly, focus on the numbers.",
                f"Stats: {json.dumps(stats, ensure_ascii=False)}\nQuery: {query}",
                temperature=0.6, max_tokens=384, model=self.ai.fast_model) or "🤔 No data available."
            if self.send:
                self.send(res)
            return res
        except Exception as e:
            return f"❌ Analysis error: {str(e)}"

    def _handle_task_analysis(self, query: str):
        """Analyze tasks up to a specified date - deterministic route (RU/EN)."""
        low = query.lower()

        # --- Date parsing: Russian and English ---
        MONTHS = {
            'jan': 1, 'january': 1, 'feb': 2, 'febr': 2, 'february': 2,
            'mar': 3, 'march': 3, 'apr': 4, 'april': 4, 'may': 5,
            'jun': 6, 'june': 6, 'jul': 7, 'july': 7, 'aug': 8, 'august': 8,
            'sep': 9, 'sept': 9, 'september': 9, 'oct': 10, 'october': 10,
            'nov': 11, 'november': 11, 'dec': 12, 'december': 12,
            'январ': 1, 'феврал': 2, 'март': 3, 'апрел': 4, 'ма': 5,
            'июн': 6, 'июл': 7, 'август': 8, 'сентябр': 9, 'октябр': 10,
            'ноябр': 11, 'декабр': 12,
        }

        target_date = None
        m = re.search(r'(?:до|by|until|before|to)\s+(\d{1,2})\s+([a-zа-я]+)', low)
        if m:
            day = int(m.group(1))
            month_word = m.group(2)
            month = None
            for key, val in MONTHS.items():
                if month_word.startswith(key):
                    month = val
                    break
            if month:
                year_m = re.search(r'(20\d{2})', low)
                year = int(year_m.group(1)) if year_m else (2027 if month < 12 else 2026)
                target_date = f"{year}-{month:02d}-{day:02d}"

        if not target_date:
            m2 = re.search(r'(20\d{2})-(\d{2})-(\d{2})', low)
            if m2:
                target_date = m2.group(0)

        if not target_date:
            return "🤔 Please specify a date, e.g., 'analyze tasks until 1 February 2027'"

        # --- Fetch tasks from DB ---
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "postgres"),
            dbname=os.getenv("DB_NAME", "rpg_stats"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS", "")
        )
        cur = conn.cursor()
        cur.execute("""
            SELECT title, due_date, priority
            FROM tasks_history
            WHERE status='pending' AND due_date BETWEEN %s AND %s
            ORDER BY due_date
        """, (date.today().isoformat(), target_date))
        rows = cur.fetchall()
        cur.close()
        conn.close()

        if not rows:
            return f"📋 No tasks found until {target_date}."

        # --- Filter: priority 1 only, skip daily tasks ---
        filtered = [
            r for r in rows
            if len(r) >= 3 and str(r[2]).strip() == '1'
            and 'ежедневная' not in r[0].lower() and 'daily' not in r[0].lower()
        ]
        if not filtered:
            return f"📋 No high-priority (1) tasks found until {target_date}."

        # --- Smart Grouping: collect all dates for each task title ---
        task_dates = defaultdict(list)
        for r in filtered:
            title = r[0]
            due = str(r[1]) if r[1] else None
            if due:
                task_dates[title].append(due)

        def format_dates(dates):
            unique_dates = sorted(set(dates))
            if len(unique_dates) == 1:
                return unique_dates[0]
            elif len(unique_dates) <= 3:
                return ', '.join(unique_dates)
            else:
                return f"{unique_dates[0]} to {unique_dates[-1]} ({len(unique_dates)} days)"

        task_list = []
        for title, dates in task_dates.items():
            date_range = format_dates(dates)
            task_list.append((title, date_range, len(dates)))

        task_list.sort(key=lambda x: x[1])
        task_list = task_list[:20]

        tasks_text = "\n".join(
            f"  • {title} ({date_range})"
            for title, date_range, count in task_list
        )

        prompt = f"""TASKS FROM SYSTEM (until {target_date}):
{tasks_text}

INSTRUCTIONS:
1. Show ONLY high-priority tasks. Group repeating ones with date ranges.
2. Brief analysis: which are critical, which can wait.
3. Format: short list + 2-3 sentences of advice.

IMPORTANT: RESPOND IN ENGLISH to help the user practice. MAX 150 WORDS."""

        response = self._llm_chat(
            "You are a productivity analyst. Respond in English, concisely and practically.",
            prompt,
            temperature=0.6,
            max_tokens=256,
            model="worker"
        )
        return response or "❌ Failed to analyze."

    def _handle_create_task(self, query: str):
        logger.info(f"🔍 DEBUG: _handle_create_task CALLED with: {query}")
        """Create a task in Nextcloud via raw CalDAV HTTP PUT - with grammar check."""
        global _pending_task
        title_match = re.search(r'["\']([^"\']+)["\']', query)
        if title_match:
            original_title = title_match.group(1).strip()
            logger.info(f"🔍 DEBUG: About to call _check_grammar with: {original_title}")
            check = self._check_grammar(original_title)
            if check["has_errors"]:
                _pending_task = {"query": query, "check": check}
                q = chr(39)
                n = chr(10)
                parts = []
                parts.append("📝 Grammar check found issues in title: " + q + original_title + q)
                parts.append("")
                parts.append("✅ Suggested: " + q + check["corrected"] + q)
                if check["errors"]:
                    parts.append("⚠️ " + check["errors"])
                if check["tip"]:
                    parts.append("💡 " + check["tip"])
                parts.append("")
                parts.append("Reply " + q + "yes" + q + " to create with corrected title, or " + q + "no" + q + " to keep original.")
                return n.join(parts)
        return self._handle_create_task_real(query)

    def _handle_create_task_real(self, query: str):
        """Actual task creation (called after grammar check passes)."""
        import caldav
        import vobject
        import requests
        import uuid
        from datetime import datetime, timedelta
        import urllib3
        urllib3.disable_warnings()

        low = query.lower()
        
        # Extract title
        title_match = re.search(r'["\']([^"\']+)["\']', query)
        if not title_match:
            title_match = re.search(r'create\s+(?:a\s+)?task\s+(?:with\s+)?(?:name\s+)?["\']?(.+?)["\']?\s+by', low)
        
        if not title_match:
            return "🤔 Please specify the task name, e.g., 'Create a task with name \"Meeting\" by tomorrow'"
        
        title = title_match.group(1).strip()
        title = title[0].upper() + title[1:]

        # Extract date/time
        date_part = re.search(r'by\s+(.+)', low)
        due_date = None
        due_time = "09:00"
        
        if date_part:
            date_str = date_part.group(1).strip().rstrip('.')
            today = datetime.now()
            if 'tomorrow' in date_str:
                due_date = today + timedelta(days=1)
            elif 'today' in date_str:
                due_date = today
            elif 'next week' in date_str:
                due_date = today + timedelta(days=7)
            else:
                try:
                    if '-' in date_str:
                        due_date = datetime.strptime(date_str, "%Y-%m-%d")
                    elif '.' in date_str:
                        due_date = datetime.strptime(date_str, "%d.%m.%Y")
                except ValueError:
                    pass
            
            time_match = re.search(r'(\d{1,2})[.:](\d{2})', date_str)
            if time_match:
                due_time = f"{int(time_match.group(1)):02d}:{time_match.group(2)}"

        if not due_date:
            return f"🤔 Could not parse the date. Please use 'tomorrow', 'today', or YYYY-MM-DD."

        due_datetime = due_date.replace(hour=int(due_time.split(':')[0]), minute=int(due_time.split(':')[1]))

        try:
            NC_URL = os.getenv("NEXTCLOUD_URL", "https://nextcloud_app/remote.php/dav/")
            NC_USER = os.getenv("NEXTCLOUD_USER", "karev")
            NC_PASS = os.getenv("NEXTCLOUD_PASS", "")
            
            client = caldav.DAVClient(url=NC_URL, username=NC_USER, password=NC_PASS, ssl_verify_cert=False)
            principal = client.principal()
            target_cal = next((c for c in principal.calendars() if "задач" in c.get_display_name().lower() or "task" in c.get_display_name().lower()), None)
            if not target_cal:
                return "❌ Could not find the Tasks calendar in Nextcloud."

            # Build VCALENDAR manually
            uid = str(uuid.uuid4())
            dtstamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
            due_iso = due_datetime.strftime("%Y%m%dT%H%M%SZ")
            
            ics_body = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//RPG Assistant//EN
BEGIN:VTODO
UID:{uid}
DTSTAMP:{dtstamp}
SUMMARY:{title}
DUE:{due_iso}
STATUS:NEEDS-ACTION
END:VTODO
END:VCALENDAR"""

            # Raw HTTP PUT to the calendar URL
            cal_url = str(target_cal.url).rstrip('/')
            put_url = f"{cal_url}/{uid}.ics"
            
            resp = requests.put(
                put_url,
                data=ics_body.encode('utf-8'),
                headers={'Content-Type': 'text/calendar; charset=utf-8'},
                auth=(NC_USER, NC_PASS),
                verify=False,
                timeout=10
            )
            
            if resp.status_code in (201, 204):
                return f"✅ Task created: '{title}' due on {due_datetime.strftime('%Y-%m-%d at %H:%M')}."
            else:
                return f"❌ Failed to create task (HTTP {resp.status_code}): {resp.text[:200]}"
        except Exception as e:
            return f"❌ Failed to create task: {str(e)}"


    def _handle_confirmation(self, query: str):
        """Handle user confirmation for pending actions."""
        # In a real system, you'd check Redis or DB for pending state.
        # For now, we'll try to extract from recent context or just acknowledge.
        return "✅ Action confirmed. If you want me to create a specific task, please use: 'Create task [Name] by [Date]'."



    def _check_grammar(self, text: str) -> dict:
        """Use Ollama directly to check English grammar in a task title."""
        import os
        import requests
        logger.info(f"🔍 DEBUG: _check_grammar called with: {text}")
        n = chr(10)
        system = (
            "You are an English grammar checker. Analyze the text and:" + n +
            "1. If it is correct: respond with exactly the word OK" + n +
            "2. If it has errors: respond in this format:" + n +
            "CORRECTED: <corrected text>" + n +
            "ERRORS: <brief list of errors and rules>" + n +
            "TIP: <one short learning tip>" + n +
            "Be concise. Fix only real errors (grammar, spelling, word choice), not style."
        )
        prompt = system + n + n + "Text: " + text
        candidates = [os.getenv("OLLAMA_URL", ""), "http://ollama:11434",
                      "http://host.docker.internal:11434", "http://172.17.0.1:11434",
                      "http://localhost:11434"]
        candidates = [c for c in candidates if c]
        response = ""
        for base in candidates:
            logger.info(f"🔍 DEBUG: Trying Ollama at {base}")
            if not base:
                continue
            try:
                logger.info(f"🔍 DEBUG: Sending request to {base}/api/generate with model={os.getenv('REFLEX_MODEL', 'qwen2.5:1.5b')}")
                r = requests.post(base + "/api/generate",
                                  json={"model": os.getenv("REFLEX_MODEL", "qwen2.5:1.5b"),
                                        "prompt": prompt, "stream": False,
                                        "options": {"temperature": 0.1}},
                                  timeout=30)
                r.raise_for_status()
                logger.info(f"🔍 DEBUG: Got response status={r.status_code}, length={len(r.text)}")
                response = r.json().get("response", "")
                logger.info(f"🔍 DEBUG: Response preview: {response[:100]}...")
                logger.info(f"🔍 DEBUG: Got response from {base}: {response[:50]}...")
                break
            except Exception:
                logger.warning(f"⚠️ DEBUG: Failed to reach {base}: {type(e).__name__}")
                continue
        if not response:
            print("[grammar] WARNING: could not reach Ollama at any candidate URL - grammar check skipped")
        if not response or response.strip() == "OK":
            return {"original": text, "corrected": text, "has_errors": False, "errors": "", "tip": ""}
        corrected = text
        errors = ""
        tip = ""
        for line in response.split(n):
            line = line.strip()
            if line.startswith("CORRECTED:"):
                corrected = line[len("CORRECTED:"):].strip()
            elif line.startswith("ERRORS:"):
                errors = line[len("ERRORS:"):].strip()
            elif line.startswith("TIP:"):
                tip = line[len("TIP:"):].strip()
        return {"original": text, "corrected": corrected,
                "has_errors": corrected != text, "errors": errors, "tip": tip}

    def _handle_grammar_confirm(self, query: str, use_corrected: bool):
        """Handle yes/no response to grammar correction."""
        global _pending_task
        if not _pending_task:
            return "🤔 No pending task to confirm."
        pending = _pending_task
        _pending_task = None
        if not use_corrected:
            return self._handle_create_task_real(pending["query"])
        original = pending["check"]["original"]
        corrected = pending["check"]["corrected"]
        dq = chr(34)
        sq = chr(39)
        new_query = pending["query"].replace(dq + original + dq, dq + corrected + dq)
        new_query = new_query.replace(sq + original + sq, sq + corrected + sq)
        result = self._handle_create_task_real(new_query)
        return "✨ Used corrected title." + chr(10) + result

    def _handle_chat(self, query: str):
        try:
            res = self.ai.chat("RPG Assistant. Be concise.", f"User: {query}",
                temperature=0.7, max_tokens=256, model=self.ai.fast_model) or "..."
            if self.send:
                self.send(res)
            return res
        except Exception:
                logger.warning(f"⚠️ DEBUG: Failed to reach {base}: {type(e).__name__}")
            return "❌ Chat error."
