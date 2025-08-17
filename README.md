
# Hospital Management Dashboard Pack

This pack includes:
- Synthetic **random people** and operational data (patients, doctors, staff, appointments, admissions, billing) in `data/`.
- A ready-to-run **Streamlit dashboard**: `streamlit_app.py`.

## How to run
1. Install Python 3.10+.
2. Create a virtual environment (optional) and install dependencies:
   ```bash
   pip install streamlit pandas matplotlib
   ```
3. Unzip this pack and run:
   ```bash
   streamlit run streamlit_app.py
   ```
4. Open the local URL Streamlit prints (usually `http://localhost:8501`).

## Replace with your real data
Export CSVs from your HospitalManagementApp matching these schemas:

- **data/patients.csv**
  - patient_id, name, sex, age, blood_group, email, phone, city

- **data/doctors.csv**
  - doctor_id, name, department, specialization, experience_years, email, phone, city

- **data/staff.csv**
  - staff_id, name, role, department, email, phone

- **data/appointments.csv**
  - appointment_id, patient_id, doctor_id, date (YYYY-MM-DD), department, status, symptoms

- **data/admissions.csv**
  - admission_id, patient_id, department, admit_date (YYYY-MM-DD), discharge_date (YYYY-MM-DD), room_type, stay_days

- **data/billing.csv**
  - bill_id, patient_id, date (YYYY-MM-DD), base_charges, test_charges, procedure_charges, medicine_charges, total_amount, amount_due, paid (Yes/No)

**Note:** Keep the same column names/types. The dashboard will update automatically.

## Integration idea
If your app uses a database (e.g., MySQL/PostgreSQL), create views with these columns and export daily to `data/`. Or, adapt `streamlit_app.py` to query your DB directly using SQLAlchemy.

---
Generated on 2025-08-17.
