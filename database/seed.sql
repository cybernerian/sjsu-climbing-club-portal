-- Used for putting example data in the database
USE climbing_club;

INSERT INTO Members
    (first_name, last_name, sjsu_id, email, school_year, join_date)
VALUES
    ('John', 'Smith', 123456, 'john@example.com', 'Freshman', CURDATE()),
    ('Jane', 'Doe', 789012, 'jane@example.com', 'Sophomore', DATE('2025-09-15'));
