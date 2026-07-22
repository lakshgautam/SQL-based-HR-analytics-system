import pandas as pd
from sqlalchemy import create_engine

# Step 1: Establish Connection to MySQL
# Update 'root' and 'your_password' with your actual MySQL credentials
user = "root"
password = ""
host = "localhost"
port = "3306"
database = "hr_analytics_db"

connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
engine = create_engine(connection_string)

# Step 2: Fetch Joined Data via SQL Query
sql_query = """
SELECT 
    e.emp_id,
    CONCAT(e.first_name, ' ', e.last_name) AS full_name,
    d.department_name,
    e.salary,
    e.hire_date,
    e.is_active,
    pr.rating AS performance_rating
FROM employees e
JOIN departments d ON e.department_id = d.department_id
LEFT JOIN performance_reviews pr ON e.emp_id = pr.emp_id;
"""

# Step 3: Load Data directly into a Pandas DataFrame
df = pd.read_sql(sql_query, con=engine)

# Step 4: Run HR Analytics Operations

print("--- RAW DATA MATRIX ---")
print(df.head())
print("\n" + "="*50 + "\n")

# Analysis 1: Average Salary & Performance Rating per Department
dept_summary = df.groupby('department_name').agg(
    total_employees=('emp_id', 'count'),
    avg_salary=('salary', 'mean'),
    avg_rating=('performance_rating', 'mean')
).reset_index()

print("--- DEPARTMENT PERFORMANCE & SALARY METRICS ---")
print(dept_summary)
print("\n" + "="*50 + "\n")

# Analysis 2: Attrition Rate (Turnover Percentage)
total_emp = len(df)
left_emp = len(df[df['is_active'] == False])
attrition_rate = (left_emp / total_emp) * 100

print(f"Overall Company Attrition Rate: {attrition_rate:.2f}%")

# Analysis 3: Identify High Performers with Low Salaries (Flight Risk)
avg_company_salary = df['salary'].mean()
high_risk = df[(df['performance_rating'] >= 4) & (df['salary'] < avg_company_salary)]

print("\n--- HIGH RISK EMPLOYEES (High Performance, Below Avg Salary) ---")
print(high_risk[['full_name', 'department_name', 'salary', 'performance_rating']])