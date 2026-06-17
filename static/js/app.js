// State management
let currentTab = 'dashboard';
let currentPage = 1;
let currentLimit = 10;
let searchQuery = '';
let filterDept = '';
let filterCountry = '';

// Active chart instances
let chartSalaryDept = null;
let chartCountryDist = null;
let chartHiringTrend = null;
let chartAgeDist = null;

// Temporary variables for CRUD actions
let employeeToDelete = null;

// Department to Position mapping
const DEPT_POSITIONS = {
    'Engineering': ['Software Engineer', 'Senior Developer', 'QA Engineer', 'Systems Architect', 'DevOps Specialist'],
    'Sales': ['Sales Representative', 'Account Manager', 'Sales Executive', 'Business Developer'],
    'Marketing': ['Marketing Coordinator', 'SEO Specialist', 'Social Media Manager', 'Brand Analyst'],
    'HR': ['HR Specialist', 'Recruiter', 'HR Coordinator', 'Talent Manager'],
    'Finance': ['Financial Analyst', 'Accountant', 'Finance Manager', 'Billing Clerk'],
    'Operations': ['Operations Analyst', 'Logistics Coordinator', 'Operations Manager', 'Project Planner'],
    'IT': ['IT Support Specialist', 'Network Administrator', 'Systems Analyst', 'Helpdesk Technician']
};

// Colors for charts
const CHART_COLORS = {
    indigo: '#4f46e5',
    indigoLight: '#c7d2fe',
    emerald: '#10b981',
    emeraldLight: '#a7f3d0',
    slate: '#64748b',
    slateLight: '#cbd5e1',
    amber: '#f59e0b',
    amberLight: '#fde68a',
    rose: '#f43f5e',
    roseLight: '#fecdd3',
    sky: '#0ea5e9',
    skyLight: '#bae6fd',
    violet: '#8b5cf6',
    violetLight: '#ddd6fe'
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    switchTab('dashboard');
    setupDebouncedSearch();
});

// Switch View Tabs
function switchTab(tabName) {
    currentTab = tabName;
    
    // Toggle active classes on tab buttons
    document.getElementById('btn-tab-dashboard').classList.toggle('active', tabName === 'dashboard');
    document.getElementById('btn-tab-directory').classList.toggle('active', tabName === 'directory');
    
    // Toggle active class on panels
    document.getElementById('tab-content-dashboard').classList.toggle('active', tabName === 'dashboard');
    document.getElementById('tab-content-directory').classList.toggle('active', tabName === 'directory');
    
    // Fetch appropriate data
    if (tabName === 'dashboard') {
        fetchAnalytics();
    } else {
        fetchEmployees();
    }
}

// Fetch and load Analytics data
async function fetchAnalytics() {
    try {
        const response = await fetch('/api/analytics');
        if (!response.ok) throw new Error("Failed to load analytics");
        const data = await response.json();
        
        // Update KPI Cards
        document.getElementById('kpi-total-employees').textContent = Number(data.kpis.total_employees).toLocaleString();
        document.getElementById('kpi-attrition-rate').textContent = data.kpis.attrition_rate + '%';
        document.getElementById('kpi-avg-salary').textContent = '$' + Math.round(data.kpis.avg_salary).toLocaleString();
        document.getElementById('kpi-avg-age').textContent = data.kpis.avg_age;
        document.getElementById('kpi-top-department').textContent = data.kpis.top_department;
        
        // Render Charts
        renderSalaryDeptChart(data.salary_by_dept);
        renderCountryDistChart(data.count_by_country);
        renderHiringTrendChart(data.hiring_trend);
        renderAgeDistChart(data.age_groups);
        
    } catch (err) {
        console.error("Analytics fetch error:", err);
    }
}

// Chart 1: Salary by Dept (Bar Chart)
function renderSalaryDeptChart(data) {
    const ctx = document.getElementById('chart-salary-dept').getContext('2d');
    
    if (chartSalaryDept) {
        chartSalaryDept.destroy();
    }
    
    const labels = data.map(item => item.Department);
    const salaries = data.map(item => item.avg_sal);
    
    chartSalaryDept = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Average Salary (USD)',
                data: salaries,
                backgroundColor: CHART_COLORS.indigo,
                borderRadius: 6,
                borderWidth: 0,
                maxBarThickness: 40
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: '#f1f5f9' },
                    ticks: {
                        callback: function(value) {
                            return '$' + (value / 1000) + 'k';
                        }
                    }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

// Chart 2: Country Distribution (Doughnut Chart)
function renderCountryDistChart(data) {
    const ctx = document.getElementById('chart-country-dist').getContext('2d');
    
    if (chartCountryDist) {
        chartCountryDist.destroy();
    }
    
    const labels = data.map(item => item.Country);
    const counts = data.map(item => item.count);
    const colors = [
        CHART_COLORS.indigo, CHART_COLORS.emerald, CHART_COLORS.amber, 
        CHART_COLORS.rose, CHART_COLORS.sky, CHART_COLORS.violet, 
        '#3b82f6', '#f97316', '#a855f7', '#64748b'
    ];
    
    chartCountryDist = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: counts,
                backgroundColor: colors.slice(0, labels.length),
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: { boxWidth: 12, font: { size: 12 } }
                }
            },
            cutout: '65%'
        }
    });
}

// Chart 3: Hiring Trend Over Time (Area Line Chart)
function renderHiringTrendChart(data) {
    const ctx = document.getElementById('chart-hiring-trend').getContext('2d');
    
    if (chartHiringTrend) {
        chartHiringTrend.destroy();
    }
    
    const labels = data.map(item => item.year);
    const counts = data.map(item => item.count);
    
    chartHiringTrend = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Employees Joined',
                data: counts,
                fill: true,
                borderColor: CHART_COLORS.emerald,
                backgroundColor: 'rgba(16, 185, 129, 0.08)',
                tension: 0.3,
                borderWidth: 2,
                pointBackgroundColor: CHART_COLORS.emerald
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: '#f1f5f9' }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

// Chart 4: Age Distribution (Bar Chart)
function renderAgeDistChart(data) {
    const ctx = document.getElementById('chart-age-dist').getContext('2d');
    
    if (chartAgeDist) {
        chartAgeDist.destroy();
    }
    
    const labels = data.map(item => item.age_group);
    const counts = data.map(item => item.count);
    
    chartAgeDist = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Number of Employees',
                data: counts,
                backgroundColor: CHART_COLORS.sky,
                borderRadius: 6,
                maxBarThickness: 50
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: '#f1f5f9' }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

// Fetch and load Employees paginated directory
let filterOptionsLoaded = false;
async function fetchEmployees() {
    try {
        const queryParams = new URLSearchParams({
            page: currentPage,
            limit: currentLimit,
            search: searchQuery,
            department: filterDept,
            country: filterCountry
        });
        
        const response = await fetch(`/api/employees?${queryParams.toString()}`);
        if (!response.ok) throw new Error("Failed to load employees list");
        
        const data = await response.json();
        
        // Build table
        renderEmployeesTable(data.employees);
        
        // Update pagination details
        updatePaginationUI(data.total, data.page, data.total_pages);
        
        // Populate filter dropdowns dynamically only on initial loads
        if (!filterOptionsLoaded) {
            populateFilterOptions(data.filter_options);
            filterOptionsLoaded = true;
        }
        
    } catch (err) {
        console.error("Employee fetch error:", err);
        const tbody = document.getElementById('employee-table-body');
        tbody.innerHTML = `<tr><td colspan="9" class="loading-state" style="color: var(--danger-color)">Error loading employee records.</td></tr>`;
    }
}

// Render Employee Table Body
function renderEmployeesTable(employees) {
    const tbody = document.getElementById('employee-table-body');
    
    if (employees.length === 0) {
        tbody.innerHTML = `<tr><td colspan="10" class="loading-state">No matching employee records found.</td></tr>`;
        return;
    }
    
    tbody.innerHTML = employees.map(emp => {
        const badgeClass = emp.Attrition === 'Yes' ? 'badge-danger' : 'badge-success';
        const statusText = emp.Attrition === 'Yes' ? 'Yes' : 'No';
        return `
            <tr>
                <td><strong>${emp.Employee_ID}</strong></td>
                <td>${escapeHTML(emp.Employee_Name)}</td>
                <td>${emp.Age}</td>
                <td>${escapeHTML(emp.Country)}</td>
                <td>${escapeHTML(emp.Department)}</td>
                <td>${escapeHTML(emp.Position)}</td>
                <td>$${Number(emp.Salary).toLocaleString()}</td>
                <td>${emp.Joining_Date}</td>
                <td><span class="badge ${badgeClass}">${statusText}</span></td>
                <td class="actions-cell">
                    <button class="btn btn-secondary btn-sm" onclick="openEditModal('${emp.Employee_ID}')">Edit</button>
                    <button class="btn btn-danger btn-sm" onclick="openDeleteModal('${emp.Employee_ID}', '${escapeJS(emp.Employee_Name)}')">Delete</button>
                </td>
            </tr>
        `;
    }).join('');
}

// Dynamic Filter Population
function populateFilterOptions(options) {
    const deptSelect = document.getElementById('filter-dept');
    const countrySelect = document.getElementById('filter-country');
    
    // Save current values to restore them
    const curDept = deptSelect.value;
    const curCountry = countrySelect.value;
    
    // Clear and add placeholder
    deptSelect.innerHTML = '<option value="">All Departments</option>';
    countrySelect.innerHTML = '<option value="">All Countries</option>';
    
    options.departments.forEach(dept => {
        deptSelect.innerHTML += `<option value="${escapeHTML(dept)}">${escapeHTML(dept)}</option>`;
    });
    
    options.countries.forEach(country => {
        countrySelect.innerHTML += `<option value="${escapeHTML(country)}">${escapeHTML(country)}</option>`;
    });
    
    deptSelect.value = curDept;
    countrySelect.value = curCountry;
}

// Pagination UI rendering
function updatePaginationUI(total, page, totalPages) {
    currentPage = page;
    
    // Info text
    const info = document.getElementById('pagination-info');
    const startIdx = total === 0 ? 0 : (page - 1) * currentLimit + 1;
    const endIdx = Math.min(page * currentLimit, total);
    info.textContent = `Showing ${startIdx.toLocaleString()} to ${endIdx.toLocaleString()} of ${total.toLocaleString()} records`;
    
    // Nav Buttons
    const container = document.getElementById('pagination-controls');
    container.innerHTML = '';
    
    if (totalPages <= 1) return; // No pagination controls needed if single page
    
    // First Button
    const firstBtn = document.createElement('button');
    firstBtn.className = `pag-btn pag-btn-wide ${page === 1 ? 'disabled' : ''}`;
    firstBtn.textContent = 'First';
    firstBtn.disabled = page === 1;
    firstBtn.onclick = () => changePage(1);
    container.appendChild(firstBtn);
    
    // Prev Button
    const prevBtn = document.createElement('button');
    prevBtn.className = `pag-btn pag-btn-wide ${page === 1 ? 'disabled' : ''}`;
    prevBtn.textContent = 'Prev';
    prevBtn.disabled = page === 1;
    prevBtn.onclick = () => changePage(page - 1);
    container.appendChild(prevBtn);
    
    // Show sliding numbers (e.g. Page - 2, Page - 1, Page, Page + 1, Page + 2)
    const startPage = Math.max(1, page - 2);
    const endPage = Math.min(totalPages, page + 2);
    
    for (let p = startPage; p <= endPage; p++) {
        const btn = document.createElement('button');
        btn.className = `pag-btn ${p === page ? 'active' : ''}`;
        btn.textContent = p;
        btn.onclick = () => changePage(p);
        container.appendChild(btn);
    }
    
    // Next Button
    const nextBtn = document.createElement('button');
    nextBtn.className = `pag-btn pag-btn-wide ${page === totalPages ? 'disabled' : ''}`;
    nextBtn.textContent = 'Next';
    nextBtn.disabled = page === totalPages;
    nextBtn.onclick = () => changePage(page + 1);
    container.appendChild(nextBtn);
    
    // Last Button
    const lastBtn = document.createElement('button');
    lastBtn.className = `pag-btn pag-btn-wide ${page === totalPages ? 'disabled' : ''}`;
    lastBtn.textContent = 'Last';
    lastBtn.disabled = page === totalPages;
    lastBtn.onclick = () => changePage(totalPages);
    container.appendChild(lastBtn);
}

function changePage(p) {
    currentPage = p;
    fetchEmployees();
}

// Search and Filter Handlers
function setupDebouncedSearch() {
    const input = document.getElementById('search-input');
    let timeout = null;
    
    input.addEventListener('input', () => {
        clearTimeout(timeout);
        timeout = setTimeout(() => {
            searchQuery = input.value.trim();
            currentPage = 1; // reset page on new search
            fetchEmployees();
        }, 300);
    });
}

function applyFilters() {
    filterDept = document.getElementById('filter-dept').value;
    filterCountry = document.getElementById('filter-country').value;
    currentPage = 1; // reset page on filter change
    fetchEmployees();
}

function resetFilters() {
    document.getElementById('search-input').value = '';
    document.getElementById('filter-dept').value = '';
    document.getElementById('filter-country').value = '';
    
    searchQuery = '';
    filterDept = '';
    filterCountry = '';
    currentPage = 1;
    fetchEmployees();
}

// Add Modal Handlers
function openAddModal() {
    // Reset form
    document.getElementById('form-add-employee').reset();
    clearErrors('add');
    
    // Populate select defaults
    document.getElementById('add-dept').value = '';
    document.getElementById('add-country').value = '';
    document.getElementById('add-position').innerHTML = '<option value="">Select Department First</option>';
    
    // Default join date to today
    document.getElementById('add-join-date').value = new Date().toISOString().split('T')[0];
    
    document.getElementById('modal-add-employee').classList.add('open');
}

function closeAddModal() {
    document.getElementById('modal-add-employee').classList.remove('open');
}

function updateAddPositions() {
    const dept = document.getElementById('add-dept').value;
    const posSelect = document.getElementById('add-position');
    
    posSelect.innerHTML = '';
    
    if (!dept || !DEPT_POSITIONS[dept]) {
        posSelect.innerHTML = '<option value="">Select Department First</option>';
        return;
    }
    
    DEPT_POSITIONS[dept].forEach(pos => {
        posSelect.innerHTML += `<option value="${escapeHTML(pos)}">${escapeHTML(pos)}</option>`;
    });
}

async function submitAddEmployee(e) {
    e.preventDefault();
    clearErrors('add');
    
    const payload = {
        Employee_Name: document.getElementById('add-name').value,
        Age: document.getElementById('add-age').value,
        Country: document.getElementById('add-country').value,
        Department: document.getElementById('add-dept').value,
        Position: document.getElementById('add-position').value,
        Salary: document.getElementById('add-salary').value,
        Joining_Date: document.getElementById('add-join-date').value
    };
    
    try {
        const response = await fetch('/api/employees', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        if (response.status === 400 && data.errors) {
            displayErrors('add', data.errors);
            return;
        }
        
        if (!response.ok) {
            throw new Error(data.message || "Failed to add employee record");
        }
        
        closeAddModal();
        alert("Employee added successfully!");
        fetchEmployees();
        
    } catch (err) {
        alert(err.message);
    }
}

// Edit Modal Handlers
async function openEditModal(empId) {
    clearErrors('edit');
    
    try {
        // Find local info or fetch from backend. Since we want to ensure up-to-date data, we filter the current records
        // Or we can request a specific employee, but we can query by getting a page of 1 with specific filters, 
        // or just fetch by search of exact empId. Let's make an API call to get exact match
        const response = await fetch(`/api/employees?search=${empId}&limit=1`);
        if (!response.ok) throw new Error("Failed to retrieve employee data");
        
        const data = await response.json();
        if (data.employees.length === 0) throw new Error("Employee record not found");
        
        const emp = data.employees[0];
        
        document.getElementById('edit-id').value = emp.Employee_ID;
        document.getElementById('edit-name').value = emp.Employee_Name;
        document.getElementById('edit-age').value = emp.Age;
        document.getElementById('edit-country').value = emp.Country;
        document.getElementById('edit-dept').value = emp.Department;
        
        // Build position choices first before assigning
        updateEditPositions();
        document.getElementById('edit-position').value = emp.Position;
        
        document.getElementById('edit-salary').value = emp.Salary;
        document.getElementById('edit-join-date').value = emp.Joining_Date;
        document.getElementById('edit-attrition').value = emp.Attrition || 'No';
        
        document.getElementById('modal-edit-employee').classList.add('open');
        
    } catch (err) {
        alert(err.message);
    }
}

function closeEditModal() {
    document.getElementById('modal-edit-employee').classList.remove('open');
}

function updateEditPositions() {
    const dept = document.getElementById('edit-dept').value;
    const posSelect = document.getElementById('edit-position');
    
    posSelect.innerHTML = '';
    
    if (!dept || !DEPT_POSITIONS[dept]) {
        posSelect.innerHTML = '<option value="">Select Department First</option>';
        return;
    }
    
    DEPT_POSITIONS[dept].forEach(pos => {
        posSelect.innerHTML += `<option value="${escapeHTML(pos)}">${escapeHTML(pos)}</option>`;
    });
}

async function submitEditEmployee(e) {
    e.preventDefault();
    clearErrors('edit');
    
    const empId = document.getElementById('edit-id').value;
    const payload = {
        Employee_Name: document.getElementById('edit-name').value,
        Age: document.getElementById('edit-age').value,
        Country: document.getElementById('edit-country').value,
        Department: document.getElementById('edit-dept').value,
        Position: document.getElementById('edit-position').value,
        Salary: document.getElementById('edit-salary').value,
        Joining_Date: document.getElementById('edit-join-date').value,
        Attrition: document.getElementById('edit-attrition').value
    };
    
    try {
        const response = await fetch(`/api/employees/${empId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        if (response.status === 400 && data.errors) {
            displayErrors('edit', data.errors);
            return;
        }
        
        if (!response.ok) {
            throw new Error(data.message || "Failed to update employee record");
        }
        
        closeEditModal();
        alert("Employee details updated successfully!");
        fetchEmployees();
        
    } catch (err) {
        alert(err.message);
    }
}

// Delete Modal Handlers
function openDeleteModal(empId, name) {
    employeeToDelete = empId;
    document.getElementById('delete-id-display').textContent = empId;
    document.getElementById('delete-name-display').textContent = name;
    document.getElementById('modal-delete-employee').classList.add('open');
}

function closeDeleteModal() {
    employeeToDelete = null;
    document.getElementById('modal-delete-employee').classList.remove('open');
}

async function confirmDeleteEmployee() {
    if (!employeeToDelete) return;
    
    try {
        const response = await fetch(`/api/employees/${employeeToDelete}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.message || "Failed to delete record");
        }
        
        closeDeleteModal();
        alert("Employee record deleted successfully!");
        fetchEmployees();
        
    } catch (err) {
        alert(err.message);
    }
}

// Validation Error Utilities
function clearErrors(prefix) {
    const errorDivs = document.querySelectorAll(`[id^="err-${prefix}-"]`);
    errorDivs.forEach(div => div.textContent = '');
}

function displayErrors(prefix, errors) {
    for (const key in errors) {
        // Maps form keys to error field ids. e.g. Employee_Name -> err-add-name, Age -> err-add-age, Joining_Date -> err-add-join-date
        let fieldId = key.toLowerCase();
        if (fieldId === 'employee_name') fieldId = 'name';
        if (fieldId === 'joining_date') fieldId = 'join-date';
        
        const errorEl = document.getElementById(`err-${prefix}-${fieldId}`);
        if (errorEl) {
            errorEl.textContent = errors[key];
        }
    }
}

// Escaping inputs to prevent HTML & JS injection
function escapeHTML(str) {
    if (!str) return '';
    return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function escapeJS(str) {
    if (!str) return '';
    return str.replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/"/g, '\\"');
}
