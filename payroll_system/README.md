# SK BLACK - Employee Payroll Management System

## Major Project | Python Flask + HTML/CSS

---

### 🚀 Setup & Run

**Step 1: Install Python dependencies**
```bash
pip install flask
```

**Step 2: Run the application**
```bash
python app.py
```

**Step 3: Open browser**
```
http://localhost:5000
```

---

### 📁 Project Structure

```
payroll_system/
│
├── app.py                        # Backend - Python Flask
├── requirements.txt              # Dependencies
├── payroll.db                    # SQLite Database (auto-created)
│
└── templates/
    ├── base.html                 # SK BLACK Master Layout
    ├── dashboard.html            # Dashboard with Stats
    ├── employees.html            # Employee Directory
    ├── add_employee.html         # Add New Employee Form
    ├── payroll.html              # Payroll Records Table
    ├── generate_payroll.html     # Generate Payroll with Preview
    └── payslip.html              # Printable Payslip
```

---

### ✅ Features

- **Dashboard** — Stats, department overview, quick actions
- **Employee Management** — Add, view, delete employees
- **Payroll Generation** — Auto HRA, DA, PF, Tax calculation
- **Live Preview** — See salary breakdown before saving
- **Payslip** — Print-ready professional payslip
- **SQLite Database** — No external DB required
- **SK BLACK Theme** — Premium gold-on-black design

---

### 💰 Salary Calculation Formula

| Component        | Formula          |
|-----------------|------------------|
| HRA             | Basic × 40%      |
| DA              | Basic × 20%      |
| PF (Deduction)  | Basic × 12%      |
| Tax (Deduction) | Basic × 10%      |
| Gross Salary    | Basic+HRA+DA+Allow |
| Net Salary      | Gross − PF − Tax − Other |

---

### 🎓 Major Project Details

- **Title:** Employee Payroll Management System
- **Brand:** SK BLACK
- **Backend:** Python 3 + Flask Framework
- **Frontend:** HTML5, CSS3 (Custom SK BLACK Theme)
- **Database:** SQLite3
- **Architecture:** MVC Pattern
