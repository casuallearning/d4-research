-- d4Research KB schema v1

CREATE TABLE IF NOT EXISTS schema_meta (
  version    INTEGER PRIMARY KEY,
  applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS patches (
  id           TEXT PRIMARY KEY,
  name         TEXT,
  released_at  TEXT
);

CREATE TABLE IF NOT EXISTS sources (
  id           INTEGER PRIMARY KEY,
  url          TEXT,
  fetched_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  sha256       TEXT NOT NULL UNIQUE,
  source_type  TEXT
);

CREATE TABLE IF NOT EXISTS facts (
  id                 INTEGER PRIMARY KEY,
  topic              TEXT NOT NULL,
  body               TEXT NOT NULL,
  confidence         TEXT NOT NULL DEFAULT 'reported'
                     CHECK (confidence IN ('canonical', 'reported', 'disputed')),
  source_id          INTEGER REFERENCES sources(id),
  patch_id           TEXT REFERENCES patches(id),
  created_at         TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  embedding_version  TEXT
);

CREATE TABLE IF NOT EXISTS artifacts (
  id                 INTEGER PRIMARY KEY,
  name               TEXT NOT NULL,
  kind               TEXT NOT NULL
                     CHECK (kind IN ('build', 'rotation', 'gear', 'gem_priority', 'paragon')),
  body               TEXT NOT NULL,
  source_id          INTEGER REFERENCES sources(id),
  patch_id           TEXT REFERENCES patches(id),
  created_at         TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  embedding_version  TEXT
);

CREATE TABLE IF NOT EXISTS heuristics (
  id                 INTEGER PRIMARY KEY,
  topic              TEXT NOT NULL,
  rule               TEXT NOT NULL,
  source_id          INTEGER REFERENCES sources(id),
  created_at         TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  embedding_version  TEXT
);

CREATE TABLE IF NOT EXISTS lessons (
  id                 INTEGER PRIMARY KEY,
  topic              TEXT NOT NULL,
  body               TEXT NOT NULL,
  created_at         TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  embedding_version  TEXT
);

CREATE TABLE IF NOT EXISTS concepts (
  id        INTEGER PRIMARY KEY,
  term      TEXT NOT NULL UNIQUE,
  synonyms  TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS corrections (
  id               INTEGER PRIMARY KEY,
  target_table     TEXT NOT NULL,
  target_id        INTEGER NOT NULL,
  correction_type  TEXT NOT NULL
                   CHECK (correction_type IN ('supersede', 'annotate')),
  note             TEXT,
  source_id        INTEGER REFERENCES sources(id),
  created_at       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS discoveries (
  id                  INTEGER PRIMARY KEY,
  title               TEXT NOT NULL UNIQUE,
  class               TEXT,
  hypothesis          TEXT NOT NULL,
  body                TEXT NOT NULL,
  state               TEXT NOT NULL DEFAULT 'hypothesis'
                      CHECK (state IN ('hypothesis', 'tested', 'established', 'debunked')),
  related_facts       TEXT NOT NULL DEFAULT '[]',
  related_artifacts   TEXT NOT NULL DEFAULT '[]',
  created_at          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS discoveries_history (
  id            INTEGER PRIMARY KEY,
  discovery_id  INTEGER NOT NULL REFERENCES discoveries(id),
  body_before   TEXT NOT NULL,
  state_before  TEXT NOT NULL,
  changed_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER IF NOT EXISTS discoveries_history_trg
AFTER UPDATE OF body, state ON discoveries
WHEN OLD.body != NEW.body OR OLD.state != NEW.state
BEGIN
  INSERT INTO discoveries_history (discovery_id, body_before, state_before)
  VALUES (OLD.id, OLD.body, OLD.state);
END;

-- user_vibes: Phil-tested observations on a specific build artifact.
-- Used by the Phase 9 proposer's prefer_user_baseline=True path: when Phil's
-- measured outperforming variant exists for a (class, focus_skill), it's
-- preferred over the published Maxroll meta.
CREATE TABLE IF NOT EXISTS user_vibes (
  id                   INTEGER PRIMARY KEY,
  subject_artifact_id  INTEGER NOT NULL REFERENCES artifacts(id),
  observation          TEXT NOT NULL,
  playtime_context     TEXT,
  patch_id             TEXT REFERENCES patches(id),
  created_at           TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS user_vibes_artifact_idx
  ON user_vibes(subject_artifact_id);

-- FTS5 contentless tables (we own the originals; FTS holds searchable copies)
CREATE VIRTUAL TABLE IF NOT EXISTS facts_fts USING fts5(
  topic, body, content='facts', content_rowid='id'
);
CREATE TRIGGER IF NOT EXISTS facts_ai AFTER INSERT ON facts BEGIN
  INSERT INTO facts_fts(rowid, topic, body) VALUES (new.id, new.topic, new.body);
END;
CREATE TRIGGER IF NOT EXISTS facts_ad AFTER DELETE ON facts BEGIN
  INSERT INTO facts_fts(facts_fts, rowid, topic, body) VALUES('delete', old.id, old.topic, old.body);
END;
CREATE TRIGGER IF NOT EXISTS facts_au AFTER UPDATE ON facts BEGIN
  INSERT INTO facts_fts(facts_fts, rowid, topic, body) VALUES('delete', old.id, old.topic, old.body);
  INSERT INTO facts_fts(rowid, topic, body) VALUES (new.id, new.topic, new.body);
END;

CREATE VIRTUAL TABLE IF NOT EXISTS artifacts_fts USING fts5(
  name, body, content='artifacts', content_rowid='id'
);
CREATE TRIGGER IF NOT EXISTS artifacts_ai AFTER INSERT ON artifacts BEGIN
  INSERT INTO artifacts_fts(rowid, name, body) VALUES (new.id, new.name, new.body);
END;
CREATE TRIGGER IF NOT EXISTS artifacts_ad AFTER DELETE ON artifacts BEGIN
  INSERT INTO artifacts_fts(artifacts_fts, rowid, name, body) VALUES('delete', old.id, old.name, old.body);
END;
CREATE TRIGGER IF NOT EXISTS artifacts_au AFTER UPDATE ON artifacts BEGIN
  INSERT INTO artifacts_fts(artifacts_fts, rowid, name, body) VALUES('delete', old.id, old.name, old.body);
  INSERT INTO artifacts_fts(rowid, name, body) VALUES (new.id, new.name, new.body);
END;

CREATE VIRTUAL TABLE IF NOT EXISTS heuristics_fts USING fts5(
  topic, rule, content='heuristics', content_rowid='id'
);
CREATE TRIGGER IF NOT EXISTS heuristics_ai AFTER INSERT ON heuristics BEGIN
  INSERT INTO heuristics_fts(rowid, topic, rule) VALUES (new.id, new.topic, new.rule);
END;
CREATE TRIGGER IF NOT EXISTS heuristics_ad AFTER DELETE ON heuristics BEGIN
  INSERT INTO heuristics_fts(heuristics_fts, rowid, topic, rule) VALUES('delete', old.id, old.topic, old.rule);
END;
CREATE TRIGGER IF NOT EXISTS heuristics_au AFTER UPDATE ON heuristics BEGIN
  INSERT INTO heuristics_fts(heuristics_fts, rowid, topic, rule) VALUES('delete', old.id, old.topic, old.rule);
  INSERT INTO heuristics_fts(rowid, topic, rule) VALUES (new.id, new.topic, new.rule);
END;

CREATE VIRTUAL TABLE IF NOT EXISTS lessons_fts USING fts5(
  topic, body, content='lessons', content_rowid='id'
);
CREATE TRIGGER IF NOT EXISTS lessons_ai AFTER INSERT ON lessons BEGIN
  INSERT INTO lessons_fts(rowid, topic, body) VALUES (new.id, new.topic, new.body);
END;
CREATE TRIGGER IF NOT EXISTS lessons_ad AFTER DELETE ON lessons BEGIN
  INSERT INTO lessons_fts(lessons_fts, rowid, topic, body) VALUES('delete', old.id, old.topic, old.body);
END;
CREATE TRIGGER IF NOT EXISTS lessons_au AFTER UPDATE ON lessons BEGIN
  INSERT INTO lessons_fts(lessons_fts, rowid, topic, body) VALUES('delete', old.id, old.topic, old.body);
  INSERT INTO lessons_fts(rowid, topic, body) VALUES (new.id, new.topic, new.body);
END;

CREATE VIRTUAL TABLE IF NOT EXISTS discoveries_fts USING fts5(
  title, hypothesis, body, content='discoveries', content_rowid='id'
);
CREATE TRIGGER IF NOT EXISTS discoveries_ai AFTER INSERT ON discoveries BEGIN
  INSERT INTO discoveries_fts(rowid, title, hypothesis, body) VALUES (new.id, new.title, new.hypothesis, new.body);
END;
CREATE TRIGGER IF NOT EXISTS discoveries_ad AFTER DELETE ON discoveries BEGIN
  INSERT INTO discoveries_fts(discoveries_fts, rowid, title, hypothesis, body) VALUES('delete', old.id, old.title, old.hypothesis, old.body);
END;
CREATE TRIGGER IF NOT EXISTS discoveries_au AFTER UPDATE ON discoveries BEGIN
  INSERT INTO discoveries_fts(discoveries_fts, rowid, title, hypothesis, body) VALUES('delete', old.id, old.title, old.hypothesis, old.body);
  INSERT INTO discoveries_fts(rowid, title, hypothesis, body) VALUES (new.id, new.title, new.hypothesis, new.body);
END;

-- sqlite-vec virtual tables
CREATE VIRTUAL TABLE IF NOT EXISTS vec_facts USING vec0(
  id INTEGER PRIMARY KEY,
  embedding float[384]
);
CREATE VIRTUAL TABLE IF NOT EXISTS vec_artifacts USING vec0(
  id INTEGER PRIMARY KEY,
  embedding float[384]
);
CREATE VIRTUAL TABLE IF NOT EXISTS vec_heuristics USING vec0(
  id INTEGER PRIMARY KEY,
  embedding float[384]
);
CREATE VIRTUAL TABLE IF NOT EXISTS vec_lessons USING vec0(
  id INTEGER PRIMARY KEY,
  embedding float[384]
);

CREATE INDEX IF NOT EXISTS idx_facts_patch ON facts(patch_id);
CREATE INDEX IF NOT EXISTS idx_artifacts_patch ON artifacts(patch_id);
CREATE INDEX IF NOT EXISTS idx_corrections_target ON corrections(target_table, target_id);

INSERT OR IGNORE INTO schema_meta(version) VALUES (1);
