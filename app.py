from flask import Flask, render_template, request, redirect
from database import get_db_connection

app = Flask(__name__)


@app.route("/")
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total_companies FROM companies")
    total_companies = cursor.fetchone()["total_companies"]

    cursor.execute("SELECT COUNT(*) AS total_jobs FROM jobs")
    total_jobs = cursor.fetchone()["total_jobs"]

    cursor.execute("SELECT COUNT(*) AS total_applications FROM applications")
    total_applications = cursor.fetchone()["total_applications"]

    cursor.execute("SELECT COUNT(*) AS total_contacts FROM contacts")
    total_contacts = cursor.fetchone()["total_contacts"]

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        total_companies=total_companies,
        total_jobs=total_jobs,
        total_applications=total_applications,
        total_contacts=total_contacts
    )

@app.route("/companies")
def companies():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM companies")
    companies = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("companies.html", companies=companies)

@app.route("/add_company", methods=["GET", "POST"])
def add_company():
    if request.method == "POST":
        company_name = request.form["company_name"]
        industry = request.form["industry"]
        city = request.form["city"]
        state = request.form["state"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM companies WHERE company_name = %s AND city = %s AND state = %s",
            (company_name, city, state)
        )
        existing_company = cursor.fetchone()

        if existing_company:
            cursor.close()
            conn.close()
            return redirect("/companies")

        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO companies (company_name, industry, city, state) VALUES (%s, %s, %s, %s)",
            (company_name, industry, city, state)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/companies")

    return render_template("add_company.html")

@app.route("/delete_company/<int:company_id>")
def delete_company(company_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM companies WHERE company_id = %s", (company_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/companies")

@app.route("/edit_company/<int:company_id>", methods=["GET", "POST"])
def edit_company(company_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        company_name = request.form["company_name"]
        industry = request.form["industry"]
        city = request.form["city"]
        state = request.form["state"]

        cursor.execute(
            "UPDATE companies SET company_name=%s, industry=%s, city=%s, state=%s WHERE company_id=%s",
            (company_name, industry, city, state, company_id)
        )
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/companies")

    cursor.execute("SELECT * FROM companies WHERE company_id = %s", (company_id,))
    company = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("edit_company.html", company=company)

@app.route("/jobs")
def jobs():
    import json

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT jobs.*, companies.company_name
        FROM jobs
        LEFT JOIN companies ON jobs.company_id = companies.company_id
    """)
    jobs = cursor.fetchall()

    cursor.close()
    conn.close()

    for job in jobs:
        if job["requirements"]:
            try:
                job["requirements"] = json.loads(job["requirements"])
            except:
                job["requirements"] = []
        else:
            job["requirements"] = []

    return render_template("jobs.html", jobs=jobs)

@app.route("/add_job", methods=["GET", "POST"])
def add_job():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        import json

        company_id = request.form["company_id"]
        job_title = request.form["job_title"]
        job_type = request.form["job_type"]
        requirements_input = request.form["requirements"]

        requirements_json = json.dumps(
            [skill.strip().lower() for skill in requirements_input.split(",") if skill.strip()]
        ) if requirements_input else None

        cursor.execute(
            "INSERT INTO jobs (company_id, job_title, job_type, requirements) VALUES (%s, %s, %s, %s)",
            (company_id, job_title, job_type, requirements_json)
        )
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/jobs")

    cursor.execute("SELECT * FROM companies")
    companies = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("add_job.html", companies=companies)

@app.route("/delete_job/<int:job_id>")
def delete_job(job_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM applications WHERE job_id = %s", (job_id,))
    cursor.execute("DELETE FROM jobs WHERE job_id = %s", (job_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/jobs")

@app.route("/edit_job/<int:job_id>", methods=["GET", "POST"])
def edit_job(job_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        import json

        company_id = request.form["company_id"]
        job_title = request.form["job_title"]
        job_type = request.form["job_type"]
        requirements_input = request.form["requirements"]

        requirements_json = json.dumps(
            [skill.strip().lower() for skill in requirements_input.split(",") if skill.strip()]
        ) if requirements_input else None

        cursor.execute(
            "UPDATE jobs SET company_id=%s, job_title=%s, job_type=%s, requirements=%s WHERE job_id=%s",
            (company_id, job_title, job_type, requirements_json, job_id)
        )
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/jobs")

    cursor.execute("SELECT * FROM jobs WHERE job_id = %s", (job_id,))
    job = cursor.fetchone()

    cursor.execute("SELECT * FROM companies")
    companies = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("edit_job.html", job=job, companies=companies)

@app.route("/applications")
def applications():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT applications.*, jobs.job_title, companies.company_name
        FROM applications
        LEFT JOIN jobs ON applications.job_id = jobs.job_id
        LEFT JOIN companies ON jobs.company_id = companies.company_id
    """)
    applications = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("applications.html", applications=applications)

@app.route("/add_application", methods=["GET", "POST"])
def add_application():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        job_id = request.form["job_id"]
        application_date = request.form["application_date"]
        status = request.form["status"]

        cursor.execute(
            "INSERT INTO applications (job_id, application_date, status) VALUES (%s, %s, %s)",
            (job_id, application_date, status)
        )
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/applications")

    cursor.execute("""
        SELECT jobs.job_id, jobs.job_title, companies.company_name
        FROM jobs
        LEFT JOIN companies ON jobs.company_id = companies.company_id
    """)
    jobs = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("add_application.html", jobs=jobs)

@app.route("/delete_application/<int:application_id>")
def delete_application(application_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM applications WHERE application_id = %s", (application_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/applications")

@app.route("/edit_application/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        job_id = request.form["job_id"]
        application_date = request.form["application_date"]
        status = request.form["status"]

        cursor.execute(
            "UPDATE applications SET job_id=%s, application_date=%s, status=%s WHERE application_id=%s",
            (job_id, application_date, status, application_id)
        )
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/applications")

    # get application
    cursor.execute("SELECT * FROM applications WHERE application_id = %s", (application_id,))
    application = cursor.fetchone()

    # get jobs for dropdown
    cursor.execute("""
    SELECT jobs.job_id, jobs.job_title, companies.company_name
    FROM jobs
    LEFT JOIN companies ON jobs.company_id = companies.company_id
    """)
    jobs = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("edit_application.html", application=application, jobs=jobs)

@app.route("/contacts")
def contacts():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT contacts.*, companies.company_name
        FROM contacts
        LEFT JOIN companies ON contacts.company_id = companies.company_id
    """)
    contacts = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("contacts.html", contacts=contacts)

@app.route("/add_contact", methods=["GET", "POST"])
def add_contact():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        company_id = request.form["company_id"]
        first_name = request.form["first_name"]
        last_name = request.form["last_name"]
        job_title = request.form["job_title"]

        cursor.execute(
            "INSERT INTO contacts (company_id, first_name, last_name, job_title) VALUES (%s, %s, %s, %s)",
            (company_id, first_name, last_name, job_title)
        )
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/contacts")

    cursor.execute("SELECT * FROM companies")
    companies = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("add_contact.html", companies=companies)

@app.route("/delete_contact/<int:contact_id>")
def delete_contact(contact_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM contacts WHERE contact_id = %s", (contact_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/contacts")

@app.route("/edit_contact/<int:contact_id>", methods=["GET", "POST"])
def edit_contact(contact_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        company_id = request.form["company_id"]
        first_name = request.form["first_name"]
        last_name = request.form["last_name"]
        job_title = request.form["job_title"]

        cursor.execute(
            "UPDATE contacts SET company_id=%s, first_name=%s, last_name=%s, job_title=%s WHERE contact_id=%s",
            (company_id, first_name, last_name, job_title, contact_id)
        )
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/contacts")

    # get contact
    cursor.execute("SELECT * FROM contacts WHERE contact_id = %s", (contact_id,))
    contact = cursor.fetchone()

    # get companies for dropdown
    cursor.execute("SELECT * FROM companies")
    companies = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("edit_contact.html", contact=contact, companies=companies)

@app.route("/job_match", methods=["GET", "POST"])
def job_match():
    import json

    matched_jobs = []
    user_skills_input = ""

    if request.method == "POST":
        user_skills_input = request.form["skills"]
        user_skills = [skill.strip().lower() for skill in user_skills_input.split(",") if skill.strip()]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT jobs.job_id, jobs.job_title, jobs.requirements, companies.company_name
            FROM jobs
            LEFT JOIN companies ON jobs.company_id = companies.company_id
        """)
        jobs = cursor.fetchall()

        cursor.close()
        conn.close()

        for job in jobs:
            job_skills = []

            if job["requirements"]:
                try:
                    if isinstance(job["requirements"], str):
                        parsed = json.loads(job["requirements"])
                    else:
                        parsed = job["requirements"]

                    if isinstance(parsed, list):
                        job_skills = [str(skill).strip().lower() for skill in parsed]
                except Exception:
                    job_skills = []

            if job_skills:
                matched_count = sum(1 for skill in user_skills if skill in job_skills)
                match_percent = round((matched_count / len(job_skills)) * 100) if job_skills else 0
                missing_skills = [skill for skill in job_skills if skill not in user_skills]

                matched_jobs.append({
                    "job_title": job["job_title"],
                    "company_name": job["company_name"],
                    "match_percent": match_percent,
                    "matched_count": matched_count,
                    "total_job_skills": len(job_skills),
                    "missing_skills": missing_skills
                })

        matched_jobs.sort(key=lambda x: x["match_percent"], reverse=True)

    return render_template(
        "job_match.html",
        matched_jobs=matched_jobs,
        user_skills_input=user_skills_input
    )

if __name__ == "__main__":
    app.run(debug=True)

