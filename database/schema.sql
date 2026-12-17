CREATE DATABASE IF NOT EXISTS placetrack
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE placetrack;

SET FOREIGN_KEY_CHECKS = 0;
DROP VIEW IF EXISTS vw_recruitment_summary;
DROP TABLE IF EXISTS offers;
DROP TABLE IF EXISTS round_results;
DROP TABLE IF EXISTS recruitment_rounds;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS placement_drives;
DROP TABLE IF EXISTS recruiters;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('Admin','Placement Officer','Viewer') NOT NULL DEFAULT 'Admin',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE students (
  student_id INT AUTO_INCREMENT PRIMARY KEY,
  usn VARCHAR(20) NOT NULL UNIQUE,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  phone VARCHAR(20),
  branch VARCHAR(60) NOT NULL,
  cgpa DECIMAL(3,2) NOT NULL CHECK (cgpa BETWEEN 0 AND 10),
  backlogs INT NOT NULL DEFAULT 0 CHECK (backlogs >= 0),
  skills TEXT,
  graduation_year YEAR NOT NULL
);

CREATE TABLE companies (
  company_id INT AUTO_INCREMENT PRIMARY KEY,
  company_name VARCHAR(120) NOT NULL UNIQUE,
  industry VARCHAR(80),
  website VARCHAR(180),
  location VARCHAR(120)
);

CREATE TABLE recruiters (
  recruiter_id INT AUTO_INCREMENT PRIMARY KEY,
  company_id INT NOT NULL,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  phone VARCHAR(20),
  designation VARCHAR(80),
  FOREIGN KEY (company_id) REFERENCES companies(company_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE placement_drives (
  drive_id INT AUTO_INCREMENT PRIMARY KEY,
  company_id INT NOT NULL,
  recruiter_id INT,
  role_title VARCHAR(120) NOT NULL,
  package_lpa DECIMAL(8,2) NOT NULL CHECK (package_lpa >= 0),
  min_cgpa DECIMAL(3,2) NOT NULL DEFAULT 0 CHECK (min_cgpa BETWEEN 0 AND 10),
  max_backlogs INT NOT NULL DEFAULT 0 CHECK (max_backlogs >= 0),
  drive_date DATE NOT NULL,
  status ENUM('Planned','Active','Closed') NOT NULL DEFAULT 'Planned',
  description TEXT,
  FOREIGN KEY (company_id) REFERENCES companies(company_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  FOREIGN KEY (recruiter_id) REFERENCES recruiters(recruiter_id)
    ON UPDATE CASCADE ON DELETE SET NULL
);

CREATE TABLE applications (
  application_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  drive_id INT NOT NULL,
  applied_on TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status ENUM('Applied','Shortlisted','Interview','Selected','Rejected') NOT NULL DEFAULT 'Applied',
  UNIQUE KEY uq_student_drive (student_id, drive_id),
  FOREIGN KEY (student_id) REFERENCES students(student_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  FOREIGN KEY (drive_id) REFERENCES placement_drives(drive_id)
    ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE recruitment_rounds (
  round_id INT AUTO_INCREMENT PRIMARY KEY,
  drive_id INT NOT NULL,
  round_name VARCHAR(100) NOT NULL,
  round_order INT NOT NULL,
  round_date DATE,
  UNIQUE KEY uq_drive_round (drive_id, round_order),
  FOREIGN KEY (drive_id) REFERENCES placement_drives(drive_id)
    ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE round_results (
  result_id INT AUTO_INCREMENT PRIMARY KEY,
  application_id INT NOT NULL,
  round_id INT NOT NULL,
  result ENUM('Pending','Passed','Failed') NOT NULL DEFAULT 'Pending',
  remarks VARCHAR(255),
  UNIQUE KEY uq_application_round (application_id, round_id),
  FOREIGN KEY (application_id) REFERENCES applications(application_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  FOREIGN KEY (round_id) REFERENCES recruitment_rounds(round_id)
    ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE offers (
  offer_id INT AUTO_INCREMENT PRIMARY KEY,
  application_id INT NOT NULL UNIQUE,
  package_lpa DECIMAL(8,2) NOT NULL CHECK (package_lpa >= 0),
  offer_date DATE NOT NULL,
  offer_status ENUM('Pending','Accepted','Declined') NOT NULL DEFAULT 'Pending',
  FOREIGN KEY (application_id) REFERENCES applications(application_id)
    ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE OR REPLACE VIEW vw_recruitment_summary AS
SELECT c.company_name, r.name AS recruiter_name, d.role_title,
       COUNT(a.application_id) AS total_applications,
       SUM(CASE WHEN a.status='Selected' THEN 1 ELSE 0 END) AS selected_candidates
FROM placement_drives d
JOIN companies c ON c.company_id=d.company_id
LEFT JOIN recruiters r ON r.recruiter_id=d.recruiter_id
LEFT JOIN applications a ON a.drive_id=d.drive_id
GROUP BY d.drive_id,c.company_name,r.name,d.role_title;
