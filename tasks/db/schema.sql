-- RPG System: схема БД (автозапуск при первом старте PostgreSQL)

CREATE TABLE IF NOT EXISTS tasks_history (
    id SERIAL PRIMARY KEY,
    task_uuid VARCHAR(255) UNIQUE,
    title TEXT NOT NULL,
    description TEXT,
    created_date DATE DEFAULT CURRENT_DATE,
    due_date DATE,
    category VARCHAR(50),
    calendar_name VARCHAR(100),
    status VARCHAR(20) DEFAULT 'pending',
    completed_at TIMESTAMP,
    failed_at TIMESTAMP,
    overdue_at TIMESTAMP,
    xp_reward INT DEFAULT 0,
    gold_reward INT DEFAULT 0,
    streak_bonus_applied BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS task_qualities (
    id SERIAL PRIMARY KEY,
    task_uuid VARCHAR(255) REFERENCES tasks_history(task_uuid) ON DELETE CASCADE,
    quality VARCHAR(50) NOT NULL,
    points INT NOT NULL,
    recorded_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS daily_quality_scores (
    id SERIAL PRIMARY KEY,
    stat_date DATE UNIQUE,
    strength INT DEFAULT 0, endurance INT DEFAULT 0,
    flexibility INT DEFAULT 0, speed INT DEFAULT 0,
    agility INT DEFAULT 0, total_points INT DEFAULT 0,
    current_streak INT DEFAULT 0,
    gold_earned INT DEFAULT 0,
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS achievements (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE,
    unlocked_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS achievements_progress (
    id SERIAL PRIMARY KEY,
    achievement_key VARCHAR(100),
    level INT,
    unlocked_at TIMESTAMP DEFAULT NOW(),
    reward_claimed BOOLEAN DEFAULT FALSE,
    UNIQUE(achievement_key, level)
);

CREATE TABLE IF NOT EXISTS hero_wallet (
    id SERIAL PRIMARY KEY,
    total_gold BIGINT DEFAULT 0,
    total_xp BIGINT DEFAULT 0,
    current_level INT DEFAULT 1,
    current_streak INT DEFAULT 0,
    best_streak INT DEFAULT 0,
    updated_at TIMESTAMP DEFAULT NOW()
);
INSERT INTO hero_wallet (id) VALUES (1) ON CONFLICT (id) DO NOTHING;

CREATE TABLE IF NOT EXISTS weekly_bosses (
    id SERIAL PRIMARY KEY,
    week_start DATE UNIQUE,
    name VARCHAR(100),
    max_hp INT,
    current_hp INT,
    damage_dealt INT DEFAULT 0,
    defeated BOOLEAN DEFAULT FALSE,
    loot_reward TEXT,
    gold_reward INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_insights (
    id SERIAL PRIMARY KEY,
    insight_type VARCHAR(50),
    content TEXT,
    stats_snapshot JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks_history(status);
CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks_history(completed_at);
CREATE INDEX IF NOT EXISTS idx_tasks_calendar ON tasks_history(calendar_name);
CREATE INDEX IF NOT EXISTS idx_qualities_task ON task_qualities(task_uuid);
CREATE INDEX IF NOT EXISTS idx_qualities_quality ON task_qualities(quality);
