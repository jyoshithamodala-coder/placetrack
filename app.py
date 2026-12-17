from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_connection, query_all, query_one, execute
from config import Config
import mysql.connector

app = Flask(__name__)
app.config.from_object(Config)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.template_filter("money")
def money(value):
    try:
        return f"₹{float(value):,.2f} LPA"
    except (TypeError, ValueError):
        return "—"

@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            user = query_one("SELECT user_id, username, password_hash, role FROM users WHERE username=%s AND is_active=1", (username,))
        except mysql.connector.Error as exc:
            flash(f"Database connection failed: {exc}. Check your .env settings and run schema.sql.", "danger")
            return render_template("login.html")
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    stats = query_one("""
        SELECT
          (SELECT COUNT(*) FROM students) AS students,
          (SELECT COUNT(*) FROM companies) AS companies,
          (SELECT COUNT(*) FROM recruiters) AS recruiters,
          (SELECT COUNT(*) FROM placement_drives WHERE status='Active') AS active_drives,
          (SELECT COUNT(*) FROM offers WHERE offer_status='Accepted') AS placed,
          (SELECT COUNT(*) FROM applications) AS applications
    """)
    branch_data = query_all("""
        SELECT s.branch,
               COUNT(DISTINCT s.student_id) AS total_students,
               COUNT(DISTINCT CASE WHEN o.offer_status='Accepted' THEN s.student_id END) AS placed_students
        FROM students s
        LEFT JOIN applications a ON a.student_id=s.student_id
        LEFT JOIN offers o ON o.application_id=a.application_id
        GROUP BY s.branch ORDER BY s.branch
    """)
    funnel = query_all("""
        SELECT status, COUNT(*) AS total
        FROM applications GROUP BY status
        ORDER BY FIELD(status,'Applied','Shortlisted','Interview','Selected','Rejected')
    """)
    recruiter_perf = query_all("""
        SELECT r.name AS recruiter_name, c.company_name,
               COUNT(DISTINCT a.application_id) AS applications,
               COUNT(DISTINCT CASE WHEN a.status='Selected' THEN a.application_id END) AS selected_count
        FROM recruiters r
        JOIN companies c ON c.company_id=r.company_id
        LEFT JOIN placement_drives d ON d.recruiter_id=r.recruiter_id
        LEFT JOIN applications a ON a.drive_id=d.drive_id
        GROUP BY r.recruiter_id, r.name, c.company_name
        ORDER BY selected_count DESC, applications DESC LIMIT 6
    """)
    avg = query_one("SELECT ROUND(AVG(package_lpa),2) AS avg_package, MAX(package_lpa) AS highest_package FROM offers WHERE offer_status='Accepted'")
    return render_template("dashboard.html", stats=stats, branch_data=branch_data,
                           funnel=funnel, recruiter_perf=recruiter_perf, avg=avg or {})

RESOURCE_CONFIG = {
    "students": {
        "title": "Students", "table": "students", "pk": "student_id",
        "columns": [("usn","USN"),("full_name","Full name"),("email","Email"),("branch","Branch"),("cgpa","CGPA"),("backlogs","Backlogs")],
        "fields": [("usn","USN","text"),("full_name","Full name","text"),("email","Email","email"),("phone","Phone","text"),("branch","Branch","text"),("cgpa","CGPA","number"),("backlogs","Backlogs","number"),("skills","Skills (comma separated)","text"),("graduation_year","Graduation year","number")],
        "sqlcols": "usn, full_name, email, phone, branch, cgpa, backlogs, skills, graduation_year"
    },
    "companies": {
        "title": "Companies", "table": "companies", "pk": "company_id",
        "columns": [("company_name","Company"),("industry","Industry"),("website","Website"),("location","Location")],
        "fields": [("company_name","Company name","text"),("industry","Industry","text"),("website","Website","text"),("location","Location","text")],
        "sqlcols": "company_name, industry, website, location"
    },
    "recruiters": {
        "title": "Recruiters", "table": "recruiters", "pk": "recruiter_id",
        "columns": [("name","Recruiter"),("company_name","Company"),("email","Email"),("phone","Phone"),("designation","Designation")],
        "fields": [("company_id","Company","select_company"),("name","Recruiter name","text"),("email","Email","email"),("phone","Phone","text"),("designation","Designation","text")],
        "sqlcols": "company_id, name, email, phone, designation"
    },
    "drives": {
        "title": "Placement Drives", "table": "placement_drives", "pk": "drive_id",
        "columns": [("role_title","Job role"),("company_name","Company"),("recruiter_name","Recruiter"),("package_lpa","Package (LPA)"),("drive_date","Drive date"),("status","Status")],
        "fields": [("company_id","Company","select_company"),("recruiter_id","Recruiter","select_recruiter"),("role_title","Job role","text"),("package_lpa","Package (LPA)","number"),("min_cgpa","Minimum CGPA","number"),("max_backlogs","Maximum backlogs","number"),("drive_date","Drive date","date"),("status","Status (Planned/Active/Closed)","text"),("description","Description","text")],
        "sqlcols": "company_id, recruiter_id, role_title, package_lpa, min_cgpa, max_backlogs, drive_date, status, description"
    }
}

@app.route("/<resource>")
@login_required
def resource_list(resource):
    cfg = RESOURCE_CONFIG.get(resource)
    if not cfg:
        return redirect(url_for("dashboard"))
    if resource == "recruiters":
        rows = query_all("""SELECT r.*, c.company_name FROM recruiters r JOIN companies c ON c.company_id=r.company_id ORDER BY r.recruiter_id DESC""")
    elif resource == "drives":
        rows = query_all("""SELECT d.*, c.company_name, r.name AS recruiter_name FROM placement_drives d
                            JOIN companies c ON c.company_id=d.company_id
                            LEFT JOIN recruiters r ON r.recruiter_id=d.recruiter_id
                            ORDER BY d.drive_date DESC""")
    else:
        rows = query_all(f"SELECT * FROM {cfg['table']} ORDER BY {cfg['pk']} DESC")
    companies = query_all("SELECT company_id, company_name FROM companies ORDER BY company_name")
    recruiters = query_all("SELECT recruiter_id, name FROM recruiters ORDER BY name")
    return render_template("resource.html", cfg=cfg, rows=rows, resource=resource,
                           companies=companies, recruiters=recruiters)

@app.route("/<resource>/add", methods=["POST"])
@login_required
def resource_add(resource):
    cfg = RESOURCE_CONFIG.get(resource)
    if not cfg:
        return redirect(url_for("dashboard"))
    values = []
    for field, label, kind in cfg["fields"]:
        raw = request.form.get(field, "").strip()
        if kind == "number" and raw == "":
            raw = None
        values.append(raw if raw != "" else None)
    placeholders = ", ".join(["%s"] * len(values))
    try:
        execute(f"INSERT INTO {cfg['table']} ({cfg['sqlcols']}) VALUES ({placeholders})", tuple(values))
        flash(f"{cfg['title'][:-1] if cfg['title'].endswith('s') else cfg['title']} added successfully.", "success")
    except mysql.connector.Error as exc:
        flash(f"Could not save record: {exc}", "danger")
    return redirect(url_for("resource_list", resource=resource))

@app.route("/applications")
@login_required
def applications():
    rows = query_all("""
      SELECT a.application_id, s.usn, s.full_name, c.company_name, d.role_title,
             a.applied_on, a.status
      FROM applications a JOIN students s ON s.student_id=a.student_id
      JOIN placement_drives d ON d.drive_id=a.drive_id
      JOIN companies c ON c.company_id=d.company_id
      ORDER BY a.applied_on DESC
    """)
    return render_template("applications.html", rows=rows)

@app.route("/applications/add", methods=["POST"])
@login_required
def application_add():
    try:
        execute("INSERT INTO applications (student_id, drive_id, status) VALUES (%s,%s,'Applied')",
                (request.form["student_id"], request.form["drive_id"]))
        flash("Application recorded.", "success")
    except mysql.connector.Error as exc:
        flash(f"Could not record application: {exc}", "danger")
    return redirect(url_for("applications"))

@app.route("/applications/<int:application_id>/status", methods=["POST"])
@login_required
def application_status(application_id):
    status = request.form.get("status")
    allowed = {"Applied", "Shortlisted", "Interview", "Selected", "Rejected"}
    if status not in allowed:
        flash("Invalid application status.", "danger")
    else:
        try:
            execute("UPDATE applications SET status=%s WHERE application_id=%s", (status, application_id))
            flash("Application status updated.", "success")
        except mysql.connector.Error as exc:
            flash(f"Update failed: {exc}", "danger")
    return redirect(url_for("applications"))

@app.route("/analytics")
@login_required
def analytics():
    branch = query_all("""
      SELECT s.branch, COUNT(DISTINCT s.student_id) AS students,
      COUNT(DISTINCT CASE WHEN o.offer_status='Accepted' THEN s.student_id END) AS placed
      FROM students s LEFT JOIN applications a ON a.student_id=s.student_id
      LEFT JOIN offers o ON o.application_id=a.application_id
      GROUP BY s.branch ORDER BY s.branch
    """)
    companies = query_all("""
      SELECT c.company_name, COUNT(DISTINCT a.application_id) AS applicants,
      COUNT(DISTINCT CASE WHEN a.status='Selected' THEN a.application_id END) AS selected
      FROM companies c LEFT JOIN placement_drives d ON d.company_id=c.company_id
      LEFT JOIN applications a ON a.drive_id=d.drive_id
      GROUP BY c.company_id,c.company_name ORDER BY selected DESC, applicants DESC
    """)
    recruiters = query_all("""
      SELECT r.name, c.company_name, COUNT(DISTINCT a.application_id) AS candidates,
      COUNT(DISTINCT CASE WHEN a.status='Selected' THEN a.application_id END) AS hires,
      ROUND(100*COUNT(DISTINCT CASE WHEN a.status='Selected' THEN a.application_id END) /
      NULLIF(COUNT(DISTINCT a.application_id),0),1) AS conversion_rate
      FROM recruiters r JOIN companies c ON c.company_id=r.company_id
      LEFT JOIN placement_drives d ON d.recruiter_id=r.recruiter_id
      LEFT JOIN applications a ON a.drive_id=d.drive_id
      GROUP BY r.recruiter_id,r.name,c.company_name ORDER BY hires DESC
    """)
    offers = query_one("SELECT COUNT(*) AS accepted, ROUND(AVG(package_lpa),2) AS avg_package, MAX(package_lpa) AS highest FROM offers WHERE offer_status='Accepted'")
    return render_template("analytics.html", branch=branch, companies=companies,
                           recruiters=recruiters, offers=offers or {})

@app.route("/reports")
@login_required
def reports():
    data = query_all("""
      SELECT c.company_name, d.role_title, d.package_lpa, d.drive_date,
             COUNT(a.application_id) AS applicants,
             SUM(CASE WHEN a.status='Selected' THEN 1 ELSE 0 END) AS selected
      FROM placement_drives d JOIN companies c ON c.company_id=d.company_id
      LEFT JOIN applications a ON a.drive_id=d.drive_id
      GROUP BY d.drive_id,c.company_name,d.role_title,d.package_lpa,d.drive_date
      ORDER BY d.drive_date DESC
    """)
    return render_template("reports.html", rows=data)

@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(debug=True)
