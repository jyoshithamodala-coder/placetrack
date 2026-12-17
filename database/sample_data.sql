USE placetrack;

INSERT INTO students (usn,full_name,email,phone,branch,cgpa,backlogs,skills,graduation_year) VALUES
('1BM23CS001','Aarav Sharma','aarav@example.com','9876500001','CSE',9.10,0,'Python, SQL, Flask',2027),
('1BM23CS002','Diya Rao','diya@example.com','9876500002','CSE',8.70,0,'Java, DSA, MySQL',2027),
('1BM23EC003','Kabir Nair','kabir@example.com','9876500003','ECE',8.20,0,'C, Embedded Systems',2027),
('1BM23ME004','Ananya Iyer','ananya@example.com','9876500004','Mechanical',7.90,1,'CAD, Python',2027),
('1BM23IS005','Vihaan Das','vihaan@example.com','9876500005','ISE',8.95,0,'JavaScript, React, SQL',2027),
('1BM23CS006','Sara Khan','sara@example.com','9876500006','CSE',7.80,0,'Python, Data Analysis',2027);

INSERT INTO companies (company_name,industry,website,location) VALUES
('Nexora Technologies','Information Technology','https://example.com','Bengaluru'),
('BluePeak Analytics','Data & Analytics','https://example.com','Bengaluru'),
('Vertex Systems','Engineering','https://example.com','Hyderabad');

INSERT INTO recruiters (company_id,name,email,phone,designation) VALUES
(1,'Rohan Mehta','rohan.recruiter@example.com','9000000001','Talent Acquisition Lead'),
(2,'Meera Nair','meera.recruiter@example.com','9000000002','Campus Recruiter'),
(3,'Arjun Rao','arjun.recruiter@example.com','9000000003','HR Manager');

INSERT INTO placement_drives (company_id,recruiter_id,role_title,package_lpa,min_cgpa,max_backlogs,drive_date,status,description) VALUES
(1,1,'Graduate Software Engineer',8.50,7.50,0,'2026-12-20','Active','Software development campus recruitment drive'),
(2,2,'Data Analyst',7.00,7.00,0,'2026-12-22','Active','Analytics and reporting role'),
(3,3,'Graduate Engineer Trainee',6.00,7.00,1,'2027-01-10','Planned','Engineering trainee recruitment');

INSERT INTO applications (student_id,drive_id,status) VALUES
(1,1,'Selected'),(2,1,'Interview'),(5,1,'Shortlisted'),
(1,2,'Shortlisted'),(2,2,'Selected'),(6,2,'Interview'),
(3,3,'Applied'),(4,3,'Shortlisted');

INSERT INTO recruitment_rounds (drive_id,round_name,round_order,round_date) VALUES
(1,'Online Assessment',1,'2026-12-20'),(1,'Technical Interview',2,'2026-12-21'),
(1,'HR Interview',3,'2026-12-22'),(2,'Aptitude Test',1,'2026-12-22'),
(2,'Technical Interview',2,'2026-12-23');

INSERT INTO round_results (application_id,round_id,result,remarks) VALUES
(1,1,'Passed','Strong problem-solving'),(1,2,'Passed','Technical round cleared'),
(2,1,'Passed','Assessment cleared'),(2,2,'Pending','Scheduled'),
(3,1,'Passed','Assessment cleared');

INSERT INTO offers (application_id,package_lpa,offer_date,offer_status) VALUES
(1,8.50,'2026-12-22','Accepted'),(5,7.00,'2026-12-23','Pending');
