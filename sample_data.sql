-- ============================================================
--  GYM MANAGEMENT SYSTEM — Sample Data
--  Run this AFTER schema.sql
-- ============================================================

USE gym_db;

-- ────────────────────────────────────────
--  Trainers (2 records)
-- ────────────────────────────────────────
INSERT INTO trainers (name, specialization, phone) VALUES
('Rohit Sharma',  'Weight Training',  '9876543210'),
('Priya Menon',   'Yoga & Cardio',    '9123456780');

-- ────────────────────────────────────────
--  Plans (3 records)
-- ────────────────────────────────────────
INSERT INTO plans (name, duration_months, price) VALUES
('Basic',    1,  999.00),
('Standard', 3, 2499.00),
('Premium',  6, 4499.00);

-- ────────────────────────────────────────
--  Members (3 records)
-- ────────────────────────────────────────
INSERT INTO members (name, phone, email, trainer_id, join_date) VALUES
('Aarav Joshi',   '9001122334', 'aarav@email.com',  1, '2026-01-10'),
('Sneha Patil',   '9005566778', 'sneha@email.com',  2, '2026-02-05'),
('Karan Mehta',   '9009988776', 'karan@email.com',  1, '2026-03-01');

-- ────────────────────────────────────────
--  Memberships (2 records)
-- ────────────────────────────────────────
INSERT INTO memberships (member_id, plan_id, start_date, end_date, status) VALUES
(1, 2, '2026-01-10', '2026-04-10', 'active'),
(2, 1, '2026-02-05', '2026-03-05', 'expired');

-- ────────────────────────────────────────
--  Payments (2 records)
-- ────────────────────────────────────────
INSERT INTO payments (membership_id, amount, payment_date, mode) VALUES
(1, 2499.00, '2026-01-10', 'UPI'),
(2,  999.00, '2026-02-05', 'Cash');
