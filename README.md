# PlaceTrack — Campus Placements & Recruitment Analytics

A Flask + MySQL DBMS micro-project for managing students, companies, recruiters, placement drives, applications, interview rounds, offers and recruitment analytics.

## Features
- Admin login and session-based access.
- Dashboard with student, recruiter, active-drive and offer metrics.
- Student, company, recruiter and placement-drive data entry.
- Application pipeline with status updates.
- Branch-wise, company-wise and recruiter-wise analytics.
- Drive-level placement reports and print view.
- MySQL relational schema with primary keys, foreign keys, unique/check constraints and a reporting view.
- Demonstration records for local testing.

## Requirements
- Python 3.10 or newer
- MySQL Server 8.0 or newer
- VS Code (recommended)

## Setup — Windows PowerShell
1. Extract the ZIP and open the `PlaceTrack` folder in VS Code.
2. Create and activate a virtual environment:
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, use Command Prompt:
   `venv\Scripts\activate.bat`
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env`. Set your MySQL username and password.
5. Open MySQL Workbench, connect to your local server, open `database/schema.sql`, and execute the whole script.
6. In the project terminal, run:
   ```powershell
   python database/seed_admin.py
   ```
7. Optional: populate demo records by executing `database/sample_data.sql` in Workbench.
8. Start the website:
   ```powershell
   python app.py
   ```
9. Open http://127.0.0.1:5000

## Setup — macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` with your MySQL credentials. Execute `database/schema.sql` in MySQL Workbench, then:
```bash
python database/seed_admin.py
```
Optionally execute `database/sample_data.sql` in Workbench, then:
```bash
python app.py
```
Open http://127.0.0.1:5000

## Demo login
- Username: `admin`
- Password: `PlaceTrack@123`

The `seed_admin.py` script creates or resets this demo account. Change the password before using the app beyond a classroom demonstration.

## Database reset warning
`database/schema.sql` drops and recreates the PlaceTrack tables and reporting view. Running it again deletes existing PlaceTrack data. Back up your data before re-running it.

## Notes
- The sample dataset is fictional and intended only for demonstration.
- The app expects the database to be created before starting Flask.
- The application uses parameterized SQL for form values.
- Do not expose the development server publicly. Set a strong `SECRET_KEY`, use secure deployment settings, and implement role-specific authorization before production use.
- The recruitment conversion metric is selected applications divided by applications handled by a recruiter. It is a simple project metric, not a standardized HR KPI.
- This is a classroom-ready starter implementation, not a production-certified system.

## DBMS concepts demonstrated
- Entity relationships and referential integrity.
- Primary keys, foreign keys, UNIQUE, NOT NULL, CHECK and ENUM constraints.
- Joins, subqueries, aggregate functions, GROUP BY, CASE, NULLIF and ORDER BY.
- A SQL view: `vw_recruitment_summary`.
- Normalization design target: 3NF.
