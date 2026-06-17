import sqlite3
import re
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_FILE = 'employees.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# Helper function to generate next Employee ID
def generate_next_emp_id(cursor):
    cursor.execute("SELECT Employee_ID FROM employees ORDER BY CAST(SUBSTR(Employee_ID, 4) AS INTEGER) DESC LIMIT 1")
    row = cursor.fetchone()
    if row:
        last_id = row['Employee_ID']
        # Extract numeric part
        match = re.search(r'\d+', last_id)
        if match:
            num = int(match.group())
            return f"EMP{num + 1:05d}"
    return "EMP00001"

@app.route('/')
def index():
    return render_template('index.html')

# API: List, Search, Filter and Paginate Employees
@app.route('/api/employees', methods=['GET'])
def get_employees():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    search = request.args.get('search', '', type=str)
    department = request.args.get('department', '', type=str)
    country = request.args.get('country', '', type=str)
    position = request.args.get('position', '', type=str)
    
    offset = (page - 1) * limit
    
    # Build query
    query_parts = []
    params = []
    
    if search:
        query_parts.append("(Employee_Name LIKE ? OR Employee_ID LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])
        
    if department:
        query_parts.append("Department = ?")
        params.append(department)
        
    if country:
        query_parts.append("Country = ?")
        params.append(country)
        
    if position:
        query_parts.append("Position = ?")
        params.append(position)
        
    where_clause = " WHERE " + " AND ".join(query_parts) if query_parts else ""
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get total count of matched records
    count_sql = f"SELECT COUNT(*) FROM employees{where_clause}"
    cursor.execute(count_sql, params)
    total_records = cursor.fetchone()[0]
    
    # Get items
    select_sql = f"SELECT * FROM employees{where_clause} ORDER BY Employee_ID DESC LIMIT ? OFFSET ?"
    cursor.execute(select_sql, params + [limit, offset])
    rows = cursor.fetchall()
    
    # Fetch lists of filter choices for dropdowns dynamically
    cursor.execute("SELECT DISTINCT Department FROM employees ORDER BY Department")
    departments = [r['Department'] for r in cursor.fetchall()]
    
    cursor.execute("SELECT DISTINCT Country FROM employees ORDER BY Country")
    countries = [r['Country'] for r in cursor.fetchall()]
    
    cursor.execute("SELECT DISTINCT Position FROM employees ORDER BY Position")
    positions = [r['Position'] for r in cursor.fetchall()]
    
    conn.close()
    
    employees = [dict(row) for row in rows]
    total_pages = (total_records + limit - 1) // limit
    
    return jsonify({
        'employees': employees,
        'total': total_records,
        'page': page,
        'limit': limit,
        'total_pages': total_pages,
        'filter_options': {
            'departments': departments,
            'countries': countries,
            'positions': positions
        }
    })

# API: Add new Employee
@app.route('/api/employees', methods=['POST'])
def add_employee():
    data = request.get_json() or {}
    
    name = data.get('Employee_Name', '').strip()
    age = data.get('Age')
    country = data.get('Country', '').strip()
    department = data.get('Department', '').strip()
    position = data.get('Position', '').strip()
    salary = data.get('Salary')
    joining_date = data.get('Joining_Date', '').strip()
    
    # Validation
    errors = {}
    if not name:
        errors['Employee_Name'] = "Name is required."
    if age is None or age == "":
        errors['Age'] = "Age is required."
    else:
        try:
            age = int(age)
            if age < 18 or age > 100:
                errors['Age'] = "Age must be between 18 and 100."
        except ValueError:
            errors['Age'] = "Age must be a valid integer."
            
    if not country:
        errors['Country'] = "Country is required."
    if not department:
        errors['Department'] = "Department is required."
    if not position:
        errors['Position'] = "Position is required."
        
    if salary is None or salary == "":
        errors['Salary'] = "Salary is required."
    else:
        try:
            salary = int(salary)
            if salary <= 0:
                errors['Salary'] = "Salary must be greater than 0."
        except ValueError:
            errors['Salary'] = "Salary must be a valid integer."
            
    if not joining_date:
        errors['Joining_Date'] = "Joining date is required."
    elif not re.match(r'^\d{4}-\d{2}-\d{2}$', joining_date):
        errors['Joining_Date'] = "Joining date must be in YYYY-MM-DD format."
        
    if errors:
        return jsonify({'success': False, 'errors': errors}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Generate ID
    emp_id = generate_next_emp_id(cursor)
    
    try:
        # Calculate derived fields
        monthly_income = int(salary) // 12
        try:
            joining_year = int(joining_date.split('-')[0])
            years_at_company = max(0, 2026 - joining_year)
        except Exception:
            years_at_company = 0
            
        cursor.execute("""
            INSERT INTO employees (
                Employee_ID, Employee_Name, Age, Country, Department, Position, Salary, Joining_Date,
                Attrition, MonthlyIncome, JobRole, YearsAtCompany, TotalWorkingYears, YearsInCurrentRole, YearsWithCurrManager,
                Gender, PercentSalaryHike, PerformanceRating, JobSatisfaction, WorkLifeBalance, EnvironmentSatisfaction, JobInvolvement,
                BusinessTravel, Education, EducationField, MaritalStatus, OverTime, RelationshipSatisfaction, StockOptionLevel, TrainingTimesLastYear,
                YearsSinceLastPromotion, DailyRate, DistanceFromHome, EmployeeCount, HourlyRate, JobLevel, MonthlyRate, NumCompaniesWorked, Over18, StandardHours
            ) VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            emp_id, name, age, country, department, position, salary, joining_date,
            'No', monthly_income, position, years_at_company, years_at_company, years_at_company, years_at_company,
            'Male', 12, 3, 3, 3, 3, 3,
            'Travel_Rarely', 3, 'Medical', 'Married', 'No', 3, 0, 2,
            0, 800, 5, 1, 60, 2, 10000, 1, 'Y', 80
        ))
        conn.commit()
        
        cursor.execute("SELECT * FROM employees WHERE Employee_ID = ?", (emp_id,))
        new_emp = dict(cursor.fetchone())
        success = True
        msg = "Employee added successfully."
    except Exception as e:
        conn.rollback()
        success = False
        msg = f"Database error: {str(e)}"
        new_emp = None
        
    conn.close()
    
    if not success:
        return jsonify({'success': False, 'message': msg}), 500
    return jsonify({'success': True, 'message': msg, 'employee': new_emp}), 201

# API: Update Employee
@app.route('/api/employees/<emp_id>', methods=['PUT'])
def update_employee(emp_id):
    data = request.get_json() or {}
    
    name = data.get('Employee_Name', '').strip()
    age = data.get('Age')
    country = data.get('Country', '').strip()
    department = data.get('Department', '').strip()
    position = data.get('Position', '').strip()
    salary = data.get('Salary')
    joining_date = data.get('Joining_Date', '').strip()
    attrition = data.get('Attrition', 'No').strip()
    
    # Validation
    errors = {}
    if not name:
        errors['Employee_Name'] = "Name is required."
    if age is None or age == "":
        errors['Age'] = "Age is required."
    else:
        try:
            age = int(age)
            if age < 18 or age > 100:
                errors['Age'] = "Age must be between 18 and 100."
        except ValueError:
            errors['Age'] = "Age must be a valid integer."
            
    if not country:
        errors['Country'] = "Country is required."
    if not department:
        errors['Department'] = "Department is required."
    if not position:
        errors['Position'] = "Position is required."
        
    if salary is None or salary == "":
        errors['Salary'] = "Salary is required."
    else:
        try:
            salary = int(salary)
            if salary <= 0:
                errors['Salary'] = "Salary must be greater than 0."
        except ValueError:
            errors['Salary'] = "Salary must be a valid integer."
            
    if not joining_date:
        errors['Joining_Date'] = "Joining date is required."
    elif not re.match(r'^\d{4}-\d{2}-\d{2}$', joining_date):
        errors['Joining_Date'] = "Joining date must be in YYYY-MM-DD format."
        
    if attrition not in ['Yes', 'No']:
        errors['Attrition'] = "Attrition must be 'Yes' or 'No'."
        
    if errors:
        return jsonify({'success': False, 'errors': errors}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Verify employee exists
    cursor.execute("SELECT 1 FROM employees WHERE Employee_ID = ?", (emp_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'message': 'Employee not found.'}), 404
        
    try:
        # Calculate derived fields
        monthly_income = int(salary) // 12
        try:
            joining_year = int(joining_date.split('-')[0])
            years_at_company = max(0, 2026 - joining_year)
        except Exception:
            years_at_company = 0
            
        cursor.execute("""
            UPDATE employees 
            SET Employee_Name = ?, Age = ?, Country = ?, Department = ?, Position = ?, Salary = ?, Joining_Date = ?,
                Attrition = ?, MonthlyIncome = ?, JobRole = ?, YearsAtCompany = ?
            WHERE Employee_ID = ?
        """, (name, age, country, department, position, salary, joining_date, attrition, monthly_income, position, years_at_company, emp_id))
        conn.commit()
        
        cursor.execute("SELECT * FROM employees WHERE Employee_ID = ?", (emp_id,))
        updated_emp = dict(cursor.fetchone())
        success = True
        msg = "Employee updated successfully."
    except Exception as e:
        conn.rollback()
        success = False
        msg = f"Database error: {str(e)}"
        updated_emp = None
        
    conn.close()
    
    if not success:
        return jsonify({'success': False, 'message': msg}), 500
    return jsonify({'success': True, 'message': msg, 'employee': updated_emp})

# API: Delete Employee
@app.route('/api/employees/<emp_id>', methods=['DELETE'])
def delete_employee(emp_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Verify employee exists
    cursor.execute("SELECT 1 FROM employees WHERE Employee_ID = ?", (emp_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'message': 'Employee not found.'}), 404
        
    try:
        cursor.execute("DELETE FROM employees WHERE Employee_ID = ?", (emp_id,))
        conn.commit()
        success = True
        msg = "Employee deleted successfully."
    except Exception as e:
        conn.rollback()
        success = False
        msg = f"Database error: {str(e)}"
        
    conn.close()
    
    if not success:
        return jsonify({'success': False, 'message': msg}), 500
    return jsonify({'success': True, 'message': msg})

# API: Analytics & Aggregates
@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. KPI Cards
    cursor.execute("SELECT COUNT(*), AVG(Salary), AVG(Age) FROM employees")
    total_count, avg_salary, avg_age = cursor.fetchone()
    
    cursor.execute("""
        SELECT Department, COUNT(*) as cnt 
        FROM employees 
        GROUP BY Department 
        ORDER BY cnt DESC 
        LIMIT 1
    """)
    top_dept_row = cursor.fetchone()
    top_department = top_dept_row['Department'] if top_dept_row else "N/A"
    
    # Attrition Rate
    cursor.execute("SELECT AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END) * 100 FROM employees")
    attrition_rate = cursor.fetchone()[0] or 0.0
    
    kpis = {
        'total_employees': total_count,
        'avg_salary': round(avg_salary, 2) if avg_salary else 0,
        'avg_age': round(avg_age, 1) if avg_age else 0,
        'top_department': top_department,
        'attrition_rate': round(attrition_rate, 1)
    }
    
    # 2. Avg Salary by Department
    cursor.execute("""
        SELECT Department, ROUND(AVG(Salary), 2) as avg_sal
        FROM employees 
        GROUP BY Department 
        ORDER BY avg_sal DESC
    """)
    salary_by_dept = [dict(row) for row in cursor.fetchall()]
    
    # 3. Employee Count by Country
    cursor.execute("""
        SELECT Country, COUNT(*) as count
        FROM employees 
        GROUP BY Country 
        ORDER BY count DESC
    """)
    count_by_country = [dict(row) for row in cursor.fetchall()]
    
    # 4. Age Distribution Groups
    cursor.execute("""
        SELECT 
            CASE 
                WHEN Age BETWEEN 20 AND 29 THEN '20-29'
                WHEN Age BETWEEN 30 AND 39 THEN '30-39'
                WHEN Age BETWEEN 40 AND 49 THEN '40-49'
                WHEN Age BETWEEN 50 AND 59 THEN '50-59'
                ELSE '60+'
            END as age_group,
            COUNT(*) as count
        FROM employees
        GROUP BY age_group
        ORDER BY age_group
    """)
    age_groups = [dict(row) for row in cursor.fetchall()]
    
    # 5. Hiring Trend by Year
    cursor.execute("""
        SELECT SUBSTR(Joining_Date, 1, 4) as year, COUNT(*) as count
        FROM employees
        GROUP BY year
        ORDER BY year
    """)
    hiring_trend = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        'kpis': kpis,
        'salary_by_dept': salary_by_dept,
        'count_by_country': count_by_country,
        'age_groups': age_groups,
        'hiring_trend': hiring_trend
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
