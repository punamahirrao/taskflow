-- Run as the RDS administrator before importing initial_data.sql or running migrate.
-- This creates the database only; it does not change an existing database's schema.
-- The matching schema snapshot targets MySQL 8.4.
CREATE DATABASE IF NOT EXISTS taskflow
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE taskflow;

SELECT DATABASE() AS selected_database, VERSION() AS mysql_version;
