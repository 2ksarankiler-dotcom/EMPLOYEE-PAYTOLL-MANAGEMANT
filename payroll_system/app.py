from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'sk_black_payroll_2024'

DB = 'payroll.db'
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'photos')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        department TEXT NOT NULL,
        designation TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        basic_salary REAL NOT NULL,
        join_date TEXT,
        status TEXT DEFAULT 'Active',
        photo TEXT,
        address TEXT,
        gender TEXT,
        dob TEXT,
        blood_group TEXT,
        emergency_contact TEXT
    )''')
    for col in [
        "ALTER TABLE employees ADD COLUMN photo TEXT",
        "ALTER TABLE employees ADD COLUMN address TEXT",
        "ALTER TABLE employees ADD COLUMN gender TEXT",
        "ALTER TABLE employees ADD COLUMN dob TEXT",
        "ALTER TABLE employees ADD COLUMN blood_group TEXT",
        "ALTER TABLE employees ADD COLUMN emergency_contact TEXT",
    ]:
        try:
            c.execute(col)
        except:
            pass

    c.execute('''CREATE TABLE IF NOT EXISTS payroll (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT NOT NULL,
        month TEXT NOT NULL,
        year INTEGER NOT NULL,
        basic REAL,
        hra REAL,
        da REAL,
        other_allowance REAL,
        pf REAL,
        tax REAL,
        other_deduction REAL,
        gross_salary REAL,
        net_salary REAL,
        generated_on TEXT
    )''')

    sample = [
        ('EMP001','Arjun Kumar','IT','Senior Developer','arjun@skblack.com','9876543210',75000,'2021-06-01'),
        ('EMP002','Priya Sharma','HR','HR Manager','priya@skblack.com','9876543211',60000,'2020-03-15'),
        ('EMP003','Rahul Verma','Finance','Accountant','rahul@skblack.com','9876543212',55000,'2022-01-10'),
        ('EMP004','Sneha Patel','IT','UI Developer','sneha@skblack.com','9876543213',65000,'2021-09-20'),
        ('EMP005','Kiran Das','Operations','Team Lead','kiran@skblack.com','9876543214',70000,'2019-11-05'),
    ]
    for s in sample:
        try:
            c.execute('INSERT INTO employees (emp_id,name,department,designation,email,phone,basic_salary,join_date) VALUES (?,?,?,?,?,?,?,?)', s)
        except:
            pass
    conn.commit()
    conn.close()

@app.route('/')
def dashboard():
    conn = get_db()
    total_emp = conn.execute('SELECT COUNT(*) as c FROM employees WHERE status="Active"').fetchone()['c']
    total_payroll = conn.execute('SELECT COUNT(*) as c FROM payroll').fetchone()['c']
    total_paid = conn.execute('SELECT SUM(net_salary) as s FROM payroll').fetchone()['s'] or 0
    depts = conn.execute('SELECT department, COUNT(*) as cnt FROM employees GROUP BY department').fetchall()
    recent = conn.execute('SELECT p.*, e.name FROM payroll p JOIN employees e ON p.emp_id=e.emp_id ORDER BY p.id DESC LIMIT 5').fetchall()
    conn.close()
    return render_template('dashboard.html', total_emp=total_emp, total_payroll=total_payroll,
                           total_paid=total_paid, depts=depts, recent=recent)

@app.route('/employees')
def employees():
    conn = get_db()
    emps = conn.execute('SELECT * FROM employees ORDER BY department, name').fetchall()
    dept_rows = conn.execute(
        'SELECT department as name, COUNT(*) as count FROM employees GROUP BY department ORDER BY department'
    ).fetchall()
    conn.close()
    departments = [{'name': r['name'], 'count': r['count']} for r in dept_rows]
    return render_template('employees.html', employees=emps, departments=departments)

@app.route('/employee/add', methods=['GET','POST'])
def add_employee():
    if request.method == 'POST':
        d = request.form
        photo_filename = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                photo_filename = f"{d['emp_id']}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, photo_filename))
        conn = get_db()
        try:
            conn.execute('''INSERT INTO employees
                (emp_id,name,department,designation,email,phone,basic_salary,join_date,
                 photo,address,gender,dob,blood_group,emergency_contact)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                (d['emp_id'], d['name'], d['department'], d['designation'],
                 d['email'], d['phone'], float(d['basic_salary']), d['join_date'],
                 photo_filename, d.get('address',''), d.get('gender',''),
                 d.get('dob',''), d.get('blood_group',''), d.get('emergency_contact','')))
            conn.commit()
            flash('Employee added successfully!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
        conn.close()
        return redirect(url_for('employees'))
    import re as _re
    conn2 = get_db()
    last = conn2.execute('SELECT emp_id FROM employees ORDER BY id DESC LIMIT 1').fetchone()
    # Get all departments and their designations from DB
    dept_rows = conn2.execute('SELECT DISTINCT department FROM employees WHERE department IS NOT NULL ORDER BY department').fetchall()
    db_departments = [r[0] for r in dept_rows]
    desig_rows = conn2.execute('SELECT DISTINCT department, designation FROM employees WHERE department IS NOT NULL AND designation IS NOT NULL ORDER BY department, designation').fetchall()
    dept_desig = {}
    for r in desig_rows:
        d, des = r[0], r[1]
        if d not in dept_desig:
            dept_desig[d] = []
        if des not in dept_desig[d]:
            dept_desig[d].append(des)
    conn2.close()
    next_id = 'EMP001'
    if last:
        try:
            nums = _re.findall(r"\d+", last['emp_id'])
            next_id = f"EMP{str(int(nums[-1])+1).zfill(3)}" if nums else 'EMP001'
        except: pass
    import json
    return render_template('add_employee.html', next_emp_id=next_id, db_departments=db_departments, dept_desig_json=json.dumps(dept_desig))

@app.route('/employee/<int:id>')
def employee_detail(id):
    conn = get_db()
    emp = conn.execute('SELECT * FROM employees WHERE id=?', (id,)).fetchone()
    if not emp:
        flash('Employee not found', 'error')
        conn.close()
        return redirect(url_for('employees'))
    payrolls = conn.execute(
        'SELECT * FROM payroll WHERE emp_id=? ORDER BY year DESC, id DESC',
        (emp['emp_id'],)).fetchall()
    conn.close()
    return render_template('employee_detail.html', emp=emp, payrolls=payrolls)

@app.route('/employee/edit/<int:id>', methods=['GET','POST'])
def edit_employee(id):
    conn = get_db()
    emp = conn.execute('SELECT * FROM employees WHERE id=?', (id,)).fetchone()
    if not emp:
        flash('Employee not found', 'error')
        conn.close()
        return redirect(url_for('employees'))

    if request.method == 'POST':
        d = request.form
        photo_filename = emp['photo']  # keep existing photo by default

        # Handle new photo upload
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                # Delete old photo if exists
                if photo_filename:
                    old_path = os.path.join(UPLOAD_FOLDER, photo_filename)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                ext = file.filename.rsplit('.', 1)[1].lower()
                photo_filename = f"{d['emp_id']}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, photo_filename))

        # Remove photo if user clicked remove
        if d.get('remove_photo') == '1':
            if photo_filename:
                old_path = os.path.join(UPLOAD_FOLDER, photo_filename)
                if os.path.exists(old_path):
                    os.remove(old_path)
            photo_filename = None

        try:
            conn.execute('''UPDATE employees SET
                emp_id=?, name=?, department=?, designation=?,
                email=?, phone=?, basic_salary=?, join_date=?,
                photo=?, address=?, gender=?, dob=?,
                blood_group=?, emergency_contact=?, status=?
                WHERE id=?''',
                (d['emp_id'], d['name'], d['department'], d['designation'],
                 d['email'], d['phone'], float(d['basic_salary']), d['join_date'],
                 photo_filename, d.get('address',''), d.get('gender',''),
                 d.get('dob',''), d.get('blood_group',''),
                 d.get('emergency_contact',''), d.get('status','Active'),
                 id))
            conn.commit()
            flash('Employee updated successfully!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
        conn.close()
        return redirect(url_for('employee_detail', id=id))

    conn.close()
    return render_template('edit_employee.html', emp=emp)

@app.route('/employee/delete/<int:id>')
def delete_employee(id):
    conn = get_db()
    emp = conn.execute('SELECT photo FROM employees WHERE id=?', (id,)).fetchone()
    if emp and emp['photo']:
        photo_path = os.path.join(UPLOAD_FOLDER, emp['photo'])
        if os.path.exists(photo_path):
            os.remove(photo_path)
    conn.execute('DELETE FROM employees WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('Employee deleted!', 'success')
    return redirect(url_for('employees'))

@app.route('/payroll')
def payroll():
    conn = get_db()
    records = conn.execute('SELECT p.*, e.name, e.department FROM payroll p JOIN employees e ON p.emp_id=e.emp_id ORDER BY p.id DESC').fetchall()
    conn.close()
    return render_template('payroll.html', records=records)

@app.route('/payroll/delete/<int:id>', methods=['POST'])
def delete_payroll(id):
    conn = get_db()
    record = conn.execute('SELECT p.*, e.name FROM payroll p JOIN employees e ON p.emp_id=e.emp_id WHERE p.id=?', (id,)).fetchone()
    if record:
        conn.execute('DELETE FROM payroll WHERE id=?', (id,))
        conn.commit()
        flash(f"Payroll record deleted — {record['name']} ({record['month']} {record['year']})", 'success')
    conn.close()
    return redirect(url_for('payroll'))

@app.route('/payroll/generate', methods=['GET','POST'])
def generate_payroll():
    conn = get_db()
    if request.method == 'POST':
        d = request.form
        emp_id = d['emp_id']
        emp = conn.execute('SELECT * FROM employees WHERE emp_id=?', (emp_id,)).fetchone()
        if emp:
            # ── Duplicate check: same employee + same month + same year ──
            existing = conn.execute(
                'SELECT id FROM payroll WHERE emp_id=? AND month=? AND year=?',
                (emp_id, d['month'], int(d['year']))
            ).fetchone()
            if existing:
                flash(f"⚠️ {emp['name']} ({emp_id}) — {d['month']} {d['year']} payroll already generated! Same employee same month duplicate not allowed.", 'error')
                conn.close()
                return redirect(url_for('generate_payroll'))
            basic = emp['basic_salary']
            hra = basic * 0.40
            da = basic * 0.20
            other_allow = float(d.get('other_allowance', 0))
            pf = basic * 0.12
            tax = basic * 0.10
            other_ded = float(d.get('other_deduction', 0))
            gross = basic + hra + da + other_allow
            net = gross - pf - tax - other_ded
            conn.execute('''INSERT INTO payroll (emp_id,month,year,basic,hra,da,other_allowance,pf,tax,other_deduction,gross_salary,net_salary,generated_on)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                (emp_id, d['month'], int(d['year']), basic, hra, da, other_allow, pf, tax, other_ded, gross, net, datetime.now().strftime('%Y-%m-%d')))
            conn.commit()
            flash(f"✅ Payroll generated for {emp['name']} — {d['month']} {d['year']}", 'success')
        conn.close()
        return redirect(url_for('payroll'))
    emps = conn.execute('SELECT emp_id, name FROM employees WHERE status="Active"').fetchall()
    conn.close()
    months = ['January','February','March','April','May','June','July','August','September','October','November','December']
    return render_template('generate_payroll.html', employees=emps, months=months, current_year=datetime.now().year)

@app.route('/payroll/slip/<int:id>')
def payslip(id):
    conn = get_db()
    record = conn.execute('SELECT p.*, e.name, e.department, e.designation, e.emp_id, e.photo FROM payroll p JOIN employees e ON p.emp_id=e.emp_id WHERE p.id=?', (id,)).fetchone()
    conn.close()
    return render_template('payslip.html', r=record)

@app.route('/api/payroll_months/<emp_id>')
def payroll_months_api(emp_id):
    conn = get_db()
    rows = conn.execute(
        'SELECT month, year FROM payroll WHERE emp_id=? ORDER BY year DESC, id DESC',
        (emp_id,)
    ).fetchall()
    conn.close()
    paid = [{'month': r['month'], 'year': r['year']} for r in rows]
    from flask import jsonify
    return jsonify({'emp_id': emp_id, 'paid': paid})

@app.route('/api/employee/<emp_id>')
def get_employee_api(emp_id):
    conn = get_db()
    emp = conn.execute('SELECT * FROM employees WHERE emp_id=?', (emp_id,)).fetchone()
    conn.close()
    if emp:
        return jsonify(dict(emp))
    return jsonify({'error': 'Not found'}), 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
