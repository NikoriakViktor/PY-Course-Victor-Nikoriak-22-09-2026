-- AI log: використовувала, щоб розібратися, який JOIN краще використовувати в різних ситуаціях
-- також допомагав розібратися з помилками, при моїх варіантах запитів

INSERT INTO projects (name, slug, owner_id) VALUES
('Empty Project', 'empty-project', 3);

INSERT INTO users (email, full_name, password_hash) VALUES
('alex@example.com', 'Alex Wilson', 'hash_alex_123');

-- Запит 1:
-- буде 3 рядки, бо в нас 3 проєкти, включаючи порожній
-- LEFT JOIN використовуємо, щоб включили проєкт який не має завдань
SELECT projects.name, COUNT(tasks.id) AS task_count
FROM projects
LEFT JOIN tasks
ON projects.id = tasks.project_id
GROUP BY projects.name;

/*
     name      | task_count
---------------+------------
 TaskFlow App  |          5
 Empty Project |          0
 Groove Finder |          5
(3 rows)
 */

 -- INNER JOIN залишить тільки 2 рядки
SELECT projects.name, COUNT(tasks.id) AS task_count
FROM projects
INNER JOIN tasks
    ON projects.id = tasks.project_id
GROUP BY projects.name;
/*
      name      | task_count
---------------+------------
 TaskFlow App  |          5
 Groove Finder |          5
(2 rows)
 */

-- Запит 2:
-- буде 5 рядків: 4 користувачі та окремий рядок для завдань без виконавця
-- FULL OUTER JOIN використовуємо, щоб додати користувачів, які не мають завдань
SELECT users.full_name, COUNT(tasks.id) AS task_count
FROM users
FULL OUTER JOIN tasks
    ON users.id = tasks.assignee_id
GROUP BY users.full_name;
/*
 full_name   | task_count
--------------+------------
              |          3
 Mike Johnson |          3
 Alex Wilson  |          0
 Sarah Brown  |          2
 Anna Smith   |          2
(5 rows)
 */

-- Запит 3:
-- буде 10 рядків, бо в нас 10 завдань
SELECT tasks.id, COUNT(comments.task_id) AS comments_count
FROM tasks
LEFT JOIN comments
ON tasks.id = comments.task_id
GROUP BY tasks.id;
/*
 id | comments_count
----+----------------
 15 |              0
 19 |              0
 10 |              0
 14 |              0
 13 |              0
 18 |              0
 11 |              0
 17 |              0
 16 |              0
 12 |              0
(10 rows)
 */

-- Запит 4:
-- буде 1 рядок, бо тільки Mike має два або більше відкритих завдань
SELECT users.full_name, COUNT(tasks.id) AS tasks_count
FROM users
JOIN tasks
ON users.id = tasks.assignee_id
WHERE tasks.status = 'todo' OR tasks.status = 'in_progress'
GROUP BY users.full_name
HAVING COUNT(tasks.id) >= 2;
/*
  full_name   | tasks_count
--------------+-------------
 Mike Johnson |           3
(1 row)
 */

-- Запит 5:
--Результат 0 бо наші дані мають дату due_date до 2026-09-01
SELECT tasks.title, tasks.due_date, projects.name, users.full_name
FROM tasks
INNER JOIN projects
    ON tasks.project_id = projects.id
LEFT JOIN users
    ON tasks.assignee_id = users.id
WHERE tasks.due_date < DATE '2026-09-01';
/*
 title | due_date | name | full_name
-------+----------+------+-----------
(0 rows)
 */

-- Запит 6:
-- буде 4 рядки, бо в Groove Finder є 4 різні пріоритети
SELECT tasks.priority, COUNT(tasks.id) AS tasks_count
FROM projects
INNER JOIN tasks
    ON projects.id = tasks.project_id
WHERE projects.name = 'Groove Finder'
GROUP BY tasks.priority;

/*
 priority | tasks_count
----------+-------------
 high     |           2
 low      |           1
 medium   |           1
 urgent   |           1
(4 rows)
 */