-- ============================================================================
-- Employee Management System - SQL schema
-- Written for SQLite (the app's default). Works on MySQL with the noted
-- tweaks: swap AUTOINCREMENT -> AUTO_INCREMENT, DATETIME defaults ->
-- CURRENT_TIMESTAMP, and NUMERIC(12,2) -> DECIMAL(12,2).
--
-- NOTE: the app itself creates these tables automatically via SQLAlchemy
-- (db.create_all()) the first time it runs. This file is provided so the
-- schema and sample data can also be inspected or applied manually.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- Table: admin
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admin (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      VARCHAR(80) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------------------------
-- Table: department
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS department (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    department_name VARCHAR(120) NOT NULL UNIQUE,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------------------------
-- Table: employee
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS employee (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(120) NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    phone         VARCHAR(20) NOT NULL,
    department_id INTEGER NOT NULL,
    salary        NUMERIC(12, 2) NOT NULL,
    joining_date  DATE NOT NULL,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES department (id)
);

CREATE INDEX IF NOT EXISTS idx_employee_name ON employee (name);
CREATE INDEX IF NOT EXISTS idx_employee_email ON employee (email);

-- ============================================================================
-- Sample data
-- ============================================================================

-- Default admin -> username: admin / password: admin123
-- (This hash is a werkzeug pbkdf2:sha256 hash of "admin123". If you change
--  the password, regenerate the hash with:
--  python -c "from werkzeug.security import generate_password_hash as g; print(g('your-password'))")
INSERT OR IGNORE INTO admin (username, password_hash)
VALUES ('admin', 'scrypt:32768:8:1$1vsBT0PcXt3vqM2f$8c296fa1fb7ac51d3eb9b4168957edd0bb644287af5a6611a82797e3d1a0a2eecc2f5a90aca0c87e53d61a96d55219cc1b277c095f71647fcfcecfbe4d857d1b');

-- Sample departments
INSERT OR IGNORE INTO department (department_name) VALUES ('Engineering');
INSERT OR IGNORE INTO department (department_name) VALUES ('Human Resources');
INSERT OR IGNORE INTO department (department_name) VALUES ('Sales');
INSERT OR IGNORE INTO department (department_name) VALUES ('Marketing');
INSERT OR IGNORE INTO department (department_name) VALUES ('Finance');

-- Sample employees (department_id assumes the insert order above: 1-5)
INSERT OR IGNORE INTO employee (name, email, phone, department_id, salary, joining_date) VALUES
    ('Ananya Sharma', 'ananya.sharma@example.com', '9840011122', 1, 95000.00, '2022-03-14'),
    ('Rohan Mehta',   'rohan.mehta@example.com',   '9840011123', 1, 88000.00, '2021-07-01'),
    ('Priya Nair',    'priya.nair@example.com',    '9840011124', 2, 62000.00, '2023-01-20'),
    ('Karthik Iyer',  'karthik.iyer@example.com',  '9840011125', 3, 71000.00, '2020-11-05'),
    ('Divya Ramesh',  'divya.ramesh@example.com',  '9840011126', 4, 68000.00, '2022-09-18'),
    ('Vikram Singh',  'vikram.singh@example.com',  '9840011127', 5, 84000.00, '2019-05-30'),
    ('Sneha Reddy',   'sneha.reddy@example.com',   '9840011128', 3, 73000.00, '2023-06-02'),
    ('Arjun Das',     'arjun.das@example.com',     '9840011129', 1, 99000.00, '2021-02-11');

-- ============================================================================
-- IMPORTANT: the app itself does NOT read this file. It seeds the same data
-- automatically on first run via utils.seed_database(). Use this script only
-- if you want to provision a database by hand (e.g. directly on a MySQL
-- server) instead of letting the app do it.
-- ============================================================================
