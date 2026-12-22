-- ============================================================
-- 校园通知行动项系统 · 数据库建表脚本（SQLite）
-- 用法：sqlite3 notice.db < schema.sql
--       （app.py 启动后会自动执行本脚本，无需手动建库）
-- ============================================================

PRAGMA foreign_keys = ON;

-- 通知表：每份上传/解析的通知一条
CREATE TABLE IF NOT EXISTS notice (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  source_file TEXT    NOT NULL,                    -- 来源文件名 / 粘贴标识
  title       TEXT    NOT NULL,                    -- 通知标题（原文第一行）
  raw_text    TEXT    NOT NULL,                    -- 通知全文（原文依据回跳的数据源）
  parsed_at   TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- 行动项表：每个「需要完成的任务」一条；无任务时保底一条以保留其余字段
CREATE TABLE IF NOT EXISTS action_item (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  notice_id   INTEGER NOT NULL REFERENCES notice(id) ON DELETE CASCADE,
  audience    TEXT,                                -- 1. 适用对象
  task        TEXT,                                -- 2. 需要完成的任务
  deadline    TEXT,                                -- 4. 截止时间 'YYYY-MM-DD HH:MM'
  entry_point TEXT,                                -- 6. 办理入口
  status      TEXT    NOT NULL DEFAULT '待处理'     -- 待处理 / 进行中 / 已完成
);
CREATE INDEX IF NOT EXISTS idx_item_deadline ON action_item(deadline);
CREATE INDEX IF NOT EXISTS idx_item_notice   ON action_item(notice_id);

-- 材料表：3. 所需材料
CREATE TABLE IF NOT EXISTS material (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  action_item_id INTEGER NOT NULL REFERENCES action_item(id) ON DELETE CASCADE,
  name           TEXT    NOT NULL,
  prepared       INTEGER NOT NULL DEFAULT 0        -- 0 未备齐 / 1 已备齐
);

-- 前置条件表：5. 前置条件
CREATE TABLE IF NOT EXISTS prerequisite (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  action_item_id INTEGER NOT NULL REFERENCES action_item(id) ON DELETE CASCADE,
  description    TEXT    NOT NULL
);

-- 原文依据表：每个抽取字段的出处（quote + 全文起止位置，可回跳高亮）
-- item_index 对应同字段多条结果中的序号（0 起），保证每条结果都能精确回跳
CREATE TABLE IF NOT EXISTS evidence (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  action_item_id INTEGER NOT NULL REFERENCES action_item(id) ON DELETE CASCADE,
  field          TEXT    NOT NULL,   -- audience / task / materials / prerequisite / deadline / entry_point
  item_index     INTEGER NOT NULL DEFAULT 0,
  quote          TEXT    NOT NULL,
  span_start     INTEGER NOT NULL,
  span_end       INTEGER NOT NULL
);

-- 冲突登记簿：7. 冲突检测引擎的输出快照（同日截止两两登记）
CREATE TABLE IF NOT EXISTS conflict (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  item_a        INTEGER REFERENCES action_item(id) ON DELETE SET NULL,
  item_b        INTEGER REFERENCES action_item(id) ON DELETE SET NULL,
  conflict_date TEXT,
  type          TEXT                 -- 同日截止 / 截止密集
);
