-- AI log: допомога з запуском PostgreSQL у Docker-контейнері та підключенням до бази даних
-- та перевірка результатів виконання запитів і генерація даних для таблиці
INSERT INTO users (email, full_name, password_hash) VALUES
('anna@example.com', 'Anna Smith', 'hash_anna_123'),
('mike@example.com', 'Mike Johnson', 'hash_mike_456'),
('sarah@example.com', 'Sarah Brown', 'hash_sarah_789');

INSERT INTO projects (name, slug, owner_id) VALUES
('Groove Finder', 'groove-finder', 1),
('TaskFlow App', 'taskflow-app', 2);


INSERT INTO tasks (
      project_id,
      title,
      description,
      status,
      priority,
      assignee_id,
      due_date
) VALUES
    (1,'Analyze music features',NULL,'todo','high',2,'2026-12-10'),
    (1, 'Calculate track tempo', 'Study BPM detection', 'in_progress', 'urgent', 1, '2026-12-05'),
    (1, 'Normalize audio data', NULL, 'done', 'medium', 3, '2026-11-25'),
    (1, 'Compare similar tracks', 'Compare audio features', 'todo', 'low', NULL, '2026-12-20'),
    (1, 'Create similarity algorithm', 'Develop matching logic', 'in_progress', 'high', 2, '2026-12-08'),
    (2, 'Design database schema', 'Plan database tables', 'done', 'urgent', 1, '2026-11-20'),
    (2, 'Add user authentication', NULL, 'todo', 'medium', NULL, '2026-12-15'),
    (2, 'Fix login bug', 'Investigate login issue', 'cancelled', 'low', 3, '2026-11-28'),
    (2, 'Write API documentation', 'Document endpoints', 'todo', 'urgent', 2, '2026-12-03'),
    (2, 'Test project endpoints', 'Check API responses', 'in_progress', 'high', NULL, '2026-12-12');


-- Запит 1:
SELECT * FROM tasks
WHERE project_id = 1;

/* id | project_id |            title            |      description       |   status    | priority | assignee_id |  due_date  |          created_at           |          updated_at
----+------------+-----------------------------+------------------------+-------------+----------+-------------+------------+-------------------------------+-------------------------------
 10 |          1 | Analyze music features      |                        | todo        | high     |           2 | 2026-12-10 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 11 |          1 | Calculate track tempo       | Study BPM detection    | in_progress | urgent   |           1 | 2026-12-05 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 12 |          1 | Normalize audio data        |                        | done        | medium   |           3 | 2026-11-25 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 13 |          1 | Compare similar tracks      | Compare audio features | todo        | low      |             | 2026-12-20 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 14 |          1 | Create similarity algorithm | Develop matching logic | in_progress | high     |           2 | 2026-12-08 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
(5 rows)
*/

-- Запит 2:
SELECT * FROM tasks
WHERE status = 'todo'
ORDER BY due_date;
/*
 id | project_id |          title          |      description       | status | priority | assignee_id |  due_date  |          created_at           |          updated_at
----+------------+-------------------------+------------------------+--------+----------+-------------+------------+-------------------------------+-------------------------------
 18 |          2 | Write API documentation | Document endpoints     | todo   | urgent   |           2 | 2026-12-03 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 10 |          1 | Analyze music features  |                        | todo   | high     |           2 | 2026-12-10 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 16 |          2 | Add user authentication |                        | todo   | medium   |             | 2026-12-15 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 13 |          1 | Compare similar tracks  | Compare audio features | todo   | low      |             | 2026-12-20 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
(4 rows)
*/

-- Запит 3:
SELECT * FROM tasks
ORDER BY
    CASE
        WHEN priority = 'urgent' THEN 1
        WHEN priority = 'high' THEN 2
        WHEN priority = 'medium' THEN 3
        WHEN priority = 'low' THEN 4
    END
LIMIT 3;
/*
  id | project_id |          title          |     description      |   status    | priority | assignee_id |  due_date  |          created_at           |          updated_at
----+------------+-------------------------+----------------------+-------------+----------+-------------+------------+-------------------------------+-------------------------------
 11 |          1 | Calculate track tempo   | Study BPM detection  | in_progress | urgent   |           1 | 2026-12-05 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 15 |          2 | Design database schema  | Plan database tables | done        | urgent   |           1 | 2026-11-20 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 18 |          2 | Write API documentation | Document endpoints   | todo        | urgent   |           2 | 2026-12-03 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
(3 rows)


 */

 -- Запит 4:
SELECT * FROM tasks
WHERE assignee_id IS NULL;
/*
  id | project_id |          title          |      description       |   status    | priority | assignee_id |  due_date  |          created_at           |          updated_at
----+------------+-------------------------+------------------------+-------------+----------+-------------+------------+-------------------------------+-------------------------------
 13 |          1 | Compare similar tracks  | Compare audio features | todo        | low      |             | 2026-12-20 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 16 |          2 | Add user authentication |                        | todo        | medium   |             | 2026-12-15 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
 19 |          2 | Test project endpoints  | Check API responses    | in_progress | high     |             | 2026-12-12 | 2026-11-30 12:34:05.743481+00 | 2026-11-30 12:34:05.743481+00
(3 rows)
 */

  -- Запит 5:
SELECT * FROM tasks
WHERE assignee_id = NULL;
-- запит повертає 0 рядків, тому що NULL означає відсутнє
-- порівняння через = NULL не працює, тому що результат такого порівняння - UNKNOWN
/*
  id | project_id | title | description | status | priority | assignee_id | due_date | created_at | updated_at
----+------------+-------+-------------+--------+----------+-------------+----------+------------+------------
(0 rows)
 */

-- Запит 6:
SELECT COUNT(*) AS count_all, COUNT(assignee_id) AS count_assignee
FROM tasks;
/*
  count_all | count_assignee
-----------+----------------
        10 |              7
(1 row)
 */

-- Запит 7:
UPDATE tasks SET status = 'in_progress'
WHERE id = 10
RETURNING status;
/*
RETURNING status;
   status
-------------
 in_progress
(1 row)

UPDATE 1
 */


-- Запит 8:
/*
taskflow_hw=#  INSERT INTO tasks (

      project_id,
      title,
      description,
      status,
      priority,
      assignee_id,
      due_date
) VALUES
    (1,'Test task for deletion',NULL,'todo','low',NULL,'2026-12-10');
INSERT 0 1
taskflow_hw=#
DELETE FROM tasks WHERE title = 'Test task for deletion';
DELETE 1
taskflow_hw=#
 */