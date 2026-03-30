-- GYM MANAGEMENT SYSTEM - Database Schema
-- Database: gym_db
-- Run this file first before sample_data.sql

CREATE DATABASE IF NOT EXISTS gym_db;
USE gym_db;

-- TABLE 1: trainers
CREATE TABLE IF NOT EXISTS trainers (
    trainer_id      INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    specialization  VARCHAR(100),
    phone           VARCHAR(15)
);

-- TABLE 2: members
CREATE TABLE IF NOT EXISTS members (
    member_id   INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    phone       VARCHAR(15),
    email       VARCHAR(100),
    trainer_id  INT,
    join_date   DATE DEFAULT (CURDATE()),
    CONSTRAINT fk_member_trainer
        FOREIGN KEY (trainer_id) REFERENCES trainers(trainer_id)
        ON DELETE SET NULL
);

-- TABLE 3: plans
CREATE TABLE IF NOT EXISTS plans (
    plan_id          INT AUTO_INCREMENT PRIMARY KEY,
    name             VARCHAR(50) NOT NULL,
    duration_months  INT NOT NULL,
    price            DECIMAL(8,2) NOT NULL
);

-- TABLE 4: memberships
CREATE TABLE IF NOT EXISTS memberships (
    membership_id  INT AUTO_INCREMENT PRIMARY KEY,
    member_id      INT NOT NULL,
    plan_id        INT NOT NULL,
    start_date     DATE NOT NULL,
    end_date       DATE NOT NULL,
    status         VARCHAR(20) DEFAULT 'active',
    CONSTRAINT fk_membership_member
        FOREIGN KEY (member_id) REFERENCES members(member_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_membership_plan
        FOREIGN KEY (plan_id) REFERENCES plans(plan_id)
        ON DELETE RESTRICT
);

-- TABLE 5: payments
CREATE TABLE IF NOT EXISTS payments (
    payment_id      INT AUTO_INCREMENT PRIMARY KEY,
    membership_id   INT NOT NULL,
    amount          DECIMAL(8,2) NOT NULL,
    payment_date    DATE DEFAULT (CURDATE()),
    mode            VARCHAR(30),
    CONSTRAINT fk_payment_membership
        FOREIGN KEY (membership_id) REFERENCES memberships(membership_id)
        ON DELETE CASCADE
);
