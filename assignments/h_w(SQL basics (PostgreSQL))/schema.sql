-- TaskFlow schema.
--
-- Four tables: a user owns projects, a project holds tasks, a task collects
-- comments. Every lesson from here to the end of the course uses these exact
-- table names, column names and status and priority values.
--
-- This file rebuilds the schema from scratch, so it is meant for a local
-- development database only. Never run it against data you care about.

DROP TABLE IF EXISTS comments, tasks, projects, users CASCADE;


CREATE TABLE users (
    id            BIGINT      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    full_name     TEXT        NOT NULL,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);


CREATE TABLE projects (
    id         BIGINT      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       TEXT        NOT NULL CHECK (name <> ''),
    slug       TEXT        NOT NULL UNIQUE,
    owner_id   BIGINT      NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);


CREATE TABLE tasks (
    id          BIGINT      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    project_id  BIGINT      NOT NULL REFERENCES projects (id) ON DELETE CASCADE,
    title       TEXT        NOT NULL CHECK (title <> ''),
    description TEXT,
    status      TEXT        NOT NULL DEFAULT 'todo'
                            CHECK (status IN ('todo', 'in_progress', 'done', 'cancelled')),
    priority    TEXT        NOT NULL DEFAULT 'medium'
                            CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    assignee_id BIGINT      REFERENCES users (id) ON DELETE SET NULL,
    due_date    DATE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);


CREATE TABLE comments (
    id         BIGINT      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    task_id    BIGINT      NOT NULL REFERENCES tasks (id) ON DELETE CASCADE,
    author_id  BIGINT      NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    body       TEXT        NOT NULL CHECK (body <> ''),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- No secondary indexes here on purpose. PostgreSQL indexes every PRIMARY KEY
-- and every UNIQUE column for you, and a foreign key column not at all. We add
-- the missing ones in the lesson -- after measuring what their absence costs.

