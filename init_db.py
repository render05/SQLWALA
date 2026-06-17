import sqlite3
import pandas as pd
import random
import urllib.request
import io
from datetime import datetime, timedelta

# Configuration
DB_FILE = 'employees.db'
CSV_FILE = 'employee_records.csv'
DATASET_URL = "https://raw.githubusercontent.com/pplonski/datasets-for-start/master/employee_attrition/HR-Employee-Attrition-All.csv"

COUNTRIES = [
    'USA', 'Canada', 'UK', 'Germany', 'France',
    'Japan', 'India', 'Australia', 'Brazil', 'South Africa'
]

# High-quality lists of names to generate unique names
FIRST_NAMES = [
    'James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda', 'William', 'Elizabeth',
    'David', 'Barbara', 'Richard', 'Susan', 'Joseph', 'Jessica', 'Thomas', 'Sarah', 'Charles', 'Karen',
    'Christopher', 'Lisa', 'Daniel', 'Nancy', 'Matthew', 'Betty', 'Anthony', 'Sandra', 'Mark', 'Margaret',
    'Donald', 'Ashley', 'Steven', 'Kimberly', 'Andrew', 'Emily', 'Paul', 'Donna', 'Joshua', 'Michelle',
    'Kenneth', 'Carol', 'Kevin', 'Amanda', 'Brian', 'Dorothy', 'Timothy', 'Melissa', 'Ronald', 'Deborah',
    'George', 'Stephanie', 'Jason', 'Rebecca', 'Edward', 'Sharon', 'Jeffrey', 'Laura', 'Ryan', 'Cynthia',
    'Jacob', 'Kathleen', 'Gary', 'Amy', 'Nicholas', 'Angela', 'Eric', 'Shirley', 'Jonathan', 'Anna',
    'Stephen', 'Brenda', 'Larry', 'Pamela', 'Justin', 'Emma', 'Scott', 'Nicole', 'Brandon', 'Helen',
    'Benjamin', 'Samantha', 'Samuel', 'Katherine', 'Gregory', 'Christine', 'Alexander', 'Debra', 'Frank', 'Rachel',
    'Patrick', 'Carolyn', 'Raymond', 'Janet', 'Jack', 'Maria', 'Dennis', 'Heather', 'Jerry', 'Tyler',
    'Diane', 'Aaron', 'Julie', 'Jose', 'Victoria', 'Adam', 'Joyce', 'Nathan', 'Lauren', 'Henry',
    'Kelly', 'Douglas', 'Christina', 'Zachary', 'Ruth', 'Peter', 'Joan', 'Kyle', 'Virginia', 'Walter',
    'Judith', 'Harold', 'Evelyn', 'Ethan', 'Mildred', 'Jeremy', 'Andrea', 'Christian', 'Keith', 'Megan'
]

LAST_NAMES = [
    'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
    'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin',
    'Lee', 'Perez', 'Thompson', 'White', 'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson',
    'Walker', 'Young', 'Allen', 'King', 'Wright', 'Scott', 'Torres', 'Nguyen', 'Hill', 'Flores',
    'Green', 'Adams', 'Nelson', 'Baker', 'Hall', 'Rivera', 'Campbell', 'Mitchell', 'Carter', 'Roberts',
    'Gomez', 'Phillips', 'Evans', 'Diaz', 'Parker', 'Cruz', 'Edwards', 'Collins', 'Reyes', 'Stewart',
    'Morris', 'Morales', 'Murphy', 'Cook', 'Rogers', 'Gutierrez', 'Ortiz', 'Morgan', 'Cooper', 'Peterson',
    'Bailey', 'Reed', 'Kelly', 'Howard', 'Ramos', 'Kim', 'Cox', 'Ward', 'Richardson', 'Watson',
    'Brooks', 'Chavez', 'Wood', 'James', 'Bennett', 'Gray', 'Mendoza', 'Ruiz', 'Hughes', 'Price',
    'Alvarez', 'Castillo', 'Sanders', 'Patel', 'Myers', 'Long', 'Ross', 'Foster', 'Jimenez', 'Porter'
]

def download_dataset():
    print(f"Downloading IBM HR Analytics Attrition dataset from: {DATASET_URL}")
    req = urllib.request.Request(DATASET_URL, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        data = response.read()
        df = pd.read_csv(io.BytesIO(data))
    print(f"Dataset successfully downloaded. Shape: {df.shape}")
    return df

def process_and_synthesize(df):
    print("Synthesizing missing columns (Names, IDs, Joining Dates, Country)...")
    
    # Ensure random state is repeatable for same-size records
    random.seed(42)
    
    used_names = set()
    records = []
    
    current_date = datetime(2026, 6, 17)
    
    for _, row in df.iterrows():
        # Generate a unique name
        while True:
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            name = f"{first} {last}"
            if name not in used_names:
                used_names.add(name)
                break
        
        # Mapping attributes
        emp_number = int(row['EmployeeNumber'])
        emp_id = f"EMP{emp_number:05d}"
        
        years_at_company = int(row['YearsAtCompany'])
        # Compute joining date based on YearsAtCompany
        join_days_ago = int(years_at_company * 365.25 + random.randint(0, 360))
        joining_date = (current_date - timedelta(days=join_days_ago)).strftime('%Y-%m-%d')
        
        country = random.choice(COUNTRIES)
        position = row['JobRole']
        salary = int(row['MonthlyIncome'] * 12)  # Annual salary
        
        # Build combined record dict
        rec = dict(row)
        rec['Employee_ID'] = emp_id
        rec['Employee_Name'] = name
        rec['Country'] = country
        rec['Position'] = position
        rec['Salary'] = salary
        rec['Joining_Date'] = joining_date
        
        records.append(rec)
        
    processed_df = pd.DataFrame(records)
    
    # Reorder columns to put primary ones first
    cols = ['Employee_ID', 'Employee_Name', 'Age', 'Gender', 'Country', 'Department', 'Position', 'Salary', 'Joining_Date', 'Attrition']
    other_cols = [c for c in processed_df.columns if c not in cols]
    processed_df = processed_df[cols + other_cols]
    
    processed_df.to_csv(CSV_FILE, index=False)
    print(f"Processed dataset saved to {CSV_FILE}")
    return processed_df

def init_db(df):
    print("Initializing SQLite database...")
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Drop table if exists to clean schema
    cursor.execute("DROP TABLE IF EXISTS employees")
    
    # Construct the CREATE TABLE statement dynamically from DataFrame columns
    columns_defs = []
    for col, dtype in zip(df.columns, df.dtypes):
        if col == 'Employee_ID':
            columns_defs.append("Employee_ID TEXT PRIMARY KEY")
        elif dtype == 'int64':
            columns_defs.append(f"{col} INTEGER")
        elif dtype == 'float64':
            columns_defs.append(f"{col} REAL")
        else:
            columns_defs.append(f"{col} TEXT")
            
    create_query = f"CREATE TABLE employees ({', '.join(columns_defs)})"
    cursor.execute(create_query)
    
    # Create indexes for optimized search, filter, and aggregate operations
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_dept ON employees(Department)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_country ON employees(Country)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_position ON employees(Position)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_joining_date ON employees(Joining_Date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_attrition ON employees(Attrition)")
    
    # Construct Insert Query dynamically
    cols = list(df.columns)
    placeholders = ", ".join(["?"] * len(cols))
    insert_query = f"INSERT INTO employees ({', '.join(cols)}) VALUES ({placeholders})"
    
    # Data to insert
    data_to_insert = [tuple(row) for _, row in df.iterrows()]
    
    cursor.executemany(insert_query, data_to_insert)
    conn.commit()
    
    # Verify count
    cursor.execute("SELECT COUNT(*) FROM employees")
    count = cursor.fetchone()[0]
    print(f"Database initialized with {count} records in 'employees' table.")
    
    conn.close()

if __name__ == "__main__":
    raw_df = download_dataset()
    processed_df = process_and_synthesize(raw_df)
    init_db(processed_df)
    print("All initialization completed successfully!")
