import streamlit as st
import pandas as pd
from datetime import date
import random

st.set_page_config(page_title="HS International Hospital Bengaluru Dashboard", layout="wide")

# ===== Data Loaders =====
@st.cache_data
def load_data():
    patients = pd.read_csv("data/patients.csv") if pd.io.common.file_exists("data/patients.csv") else pd.DataFrame(columns=["patient_id","name","mobile","age","gender"])
    doctors = pd.read_csv("data/doctors.csv") if pd.io.common.file_exists("data/doctors.csv") else pd.DataFrame(columns=["doctor_id","name","department","qualification"])
    staff = pd.read_csv("data/staff.csv") if pd.io.common.file_exists("data/staff.csv") else pd.DataFrame()
    appointments = pd.read_csv("data/appointments.csv") if pd.io.common.file_exists("data/appointments.csv") else pd.DataFrame(columns=[
        "appointment_id","patient_id","doctor_id","date","department","status","symptoms",
        "temp_patient_name","temp_patient_mobile","temp_patient_age","temp_patient_gender"
    ])
    # Ensure temp patient columns exist (for old appointments)
    for col in ["temp_patient_name","temp_patient_mobile","temp_patient_age","temp_patient_gender"]:
        if col not in appointments.columns:
            appointments[col] = ""
    admissions = pd.read_csv("data/admissions.csv") if pd.io.common.file_exists("data/admissions.csv") else pd.DataFrame()
    billing = pd.read_csv("data/billing.csv") if pd.io.common.file_exists("data/billing.csv") else pd.DataFrame(columns=["amount","date"])
    if "amount" not in billing.columns:
        for alt in ["Amount","total","Total","total_amount","charges"]:
            if alt in billing.columns:
                billing = billing.rename(columns={alt:"amount"})
                break
        if "amount" not in billing.columns:
            billing["amount"]=0
    if "date" not in billing.columns:
        for alt in ["Date","billing_date","created_at"]:
            if alt in billing.columns:
                billing = billing.rename(columns={alt:"date"})
                break
    return patients, doctors, staff, appointments, admissions, billing

patients, doctors, staff, appointments, admissions, billing = load_data()

# Randomize doctor phone numbers (simulate unique contacts)
if "contact" not in doctors.columns:
    doctors["contact"] = [f"9{random.randint(100000000,999999999)}" for _ in range(len(doctors))]

# ===== Custom Styles =====
st.markdown("""
<style>
body {background-color:#f5f6fa;}
.hero {background: linear-gradient(90deg,#0071bc,#009688); color: white; padding: 32px; border-radius: 18px;}
.card {border-radius: 12px; padding: 16px; background: #ffffff; box-shadow: 0 2px 12px rgba(0,0,0,.08); margin-bottom:16px;}
.pill {display:inline-block; padding:6px 12px; border-radius:999px; background:#e0f7fa; margin-right:6px; margin-bottom:6px}
.cta {background:#0071bc; color:#fff; padding:10px 16px; border-radius:10px; text-decoration:none}
footer {color:#607d8b; font-size: 12px; margin-top: 24px; text-align:center}
</style>
""", unsafe_allow_html=True)

# ===== Session =====
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ===== Navigation =====
menu = st.sidebar.radio("Navigate", ["Home", "Register Patient", "Book Appointment", "Departments", "Doctors", "Patient Stories", "Contact", "Admin"])

# ===== Components =====
def quick_actions():
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown("<div class='card'><h4>📞 Appointments</h4><div class='muted'>Call: 98765 43210</div></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='card'><h4>🚑 Emergency</h4><div class='muted'>Call: 080 5555 6666</div></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='card'><h4>💬 WhatsApp</h4><div class='muted'>91234 56789</div></div>", unsafe_allow_html=True)

# ===== Patient Registration =====
def register_patient_ui():
    global patients
    st.subheader("📝 Patient Registration")
    with st.form("register_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        mobile = st.text_input("Mobile Number")
        age = st.number_input("Age", min_value=0, max_value=120)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        submitted = st.form_submit_button("Register")
        if submitted:
            new_id = f"P{len(patients)+1:05d}"
            row = {
                "patient_id": new_id,
                "name": name,
                "mobile": mobile,
                "age": age,
                "gender": gender
            }
            patients = pd.concat([patients, pd.DataFrame([row])], ignore_index=True)
            patients.to_csv("data/patients.csv", index=False)
            st.success(f"✅ Patient registered successfully! ID: {new_id}")

# ===== Appointment Booking (Pending Approval) =====
def book_appointment_ui():
    global appointments
    st.subheader("📅 Book an Appointment (New Patient)")
    with st.form("appointment_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        mobile = st.text_input("Mobile Number")
        age = st.number_input("Age", min_value=0, max_value=120)
        gender = st.selectbox("Gender", ["Male","Female","Other"])
        dept = st.selectbox("Select Department", sorted(doctors["department"].dropna().unique()))
        available_docs = doctors[doctors["department"] == dept]
        doctor = st.selectbox("Select Doctor", available_docs["name"] + " (" + available_docs["doctor_id"].astype(str) + ")")
        appt_date = st.date_input("Appointment Date", min_value=date.today())
        symptoms = st.text_area("Symptoms / Reason for visit")
        submitted = st.form_submit_button("Request Appointment")
        if submitted:
            doctor_id = doctor.split("(")[-1].strip(")")
            new_id = f"A{len(appointments)+1:05d}"
            row = {
                "appointment_id": new_id,
                "patient_id": "",  # empty until confirmed
                "doctor_id": doctor_id,
                "date": pd.to_datetime(appt_date),
                "department": dept,
                "status": "Pending",
                "symptoms": symptoms,
                "temp_patient_name": name,
                "temp_patient_mobile": mobile,
                "temp_patient_age": age,
                "temp_patient_gender": gender
            }
            appointments = pd.concat([appointments, pd.DataFrame([row])], ignore_index=True)
            appointments.to_csv("data/appointments.csv", index=False)
            st.info("✅ Appointment request sent! Awaiting admin confirmation.")

# ===== Doctors Grid =====
def doctors_grid():
    st.subheader("👨‍⚕️ Our Doctors")
    if doctors.empty:
        st.info("No doctors found.")
        return
    docs = doctors.copy().fillna("")
    for chunk_start in range(0, len(docs), 3):
        c1, c2, c3 = st.columns(3)
        for i, col in enumerate([c1, c2, c3]):
            idx = chunk_start + i
            if idx >= len(docs): continue
            d = docs.iloc[idx]
            with col:
                st.markdown(f"""
                    <div class='card'>
                        <h4>{d.get('name','Doctor')}</h4>
                        <div class='muted'>{d.get('qualification','')} • {d.get('department','')}</div>
                        <div class='muted'>Doctor ID: {d.get('doctor_id','')}</div>
                        <div class='muted'>Contact: {d.get('contact','')}</div>
                    </div>
                    """, unsafe_allow_html=True)

def departments_pills():
    st.subheader("🏷️ Departments")
    depts = sorted([d for d in doctors["department"].dropna().unique()])
    if not depts:
        st.info("No departments found.")
        return
    st.markdown("".join([f"<span class='pill'>{d}</span>" for d in depts]), unsafe_allow_html=True)

# ===== Pages =====
if menu == "Home":
    st.markdown("""
        <div class='hero'>
            <h1>HS International Hospital, Bengaluru</h1>
            <p class='muted'>World-class healthcare, advanced facilities, and compassionate care for every patient.</p>
            <div style='margin-top:10px'>
                <a class='cta' href='#book'>Book Appointment</a>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("\n")
    quick_actions()
    st.markdown("---")
    departments_pills()
    st.markdown("---")
    doctors_grid()
    st.markdown("---")
    st.subheader("📰 Latest Updates")
    st.info("Stay tuned for hospital news, events, and updates.")
    st.markdown("<footer>© HS International Hospital Bengaluru</footer>", unsafe_allow_html=True)

elif menu == "Register Patient":
    register_patient_ui()

elif menu == "Book Appointment":
    st.markdown("<div id='book'></div>", unsafe_allow_html=True)
    book_appointment_ui()

elif menu == "Departments":
    departments_pills()

elif menu == "Doctors":
    doctors_grid()

elif menu == "Patient Stories":
    st.subheader("💚 Patient Stories")
    st.info("Read inspiring patient experiences and testimonials.")

elif menu == "Contact":
    st.subheader("📍 Contact & Location")
    c1, c2 = st.columns(2)
    with c1:
        st.write("HS International Hospital, Uttarahalli Main Road, Bengaluru — 560060")
        st.write("Email: info@hsihospital.com")
        st.write("Helpline: 080 5555 6666")
        st.write("Appointments: 98765 43210 | WhatsApp: 91234 56789")
    with c2:
        st.map(pd.DataFrame({"lat": [12.9091], "lon": [77.4875]}))

# ===== Admin =====
elif menu == "Admin":
    st.subheader("🔐 Admin Login")
    if not st.session_state.logged_in:
        cols = st.columns(3)
        with cols[1]:
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            if st.button("Login"):
                if username == "admin" and password == "admin123":
                    st.session_state.logged_in = True
                    st.experimental_rerun()
                else:
                    st.error("Invalid credentials")
    else:
        st.title("📊 Admin Dashboard")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Patients", len(patients))
        c2.metric("Doctors", len(doctors))
        c3.metric("Appointments", len(appointments))
        c4.metric("Revenue (₹)", f"{billing['amount'].sum():,.0f}")

        st.markdown("---")
        # ===== Pending Appointments =====
        with st.expander("Pending Appointments", expanded=True):
            pending = appointments[appointments["status"]=="Pending"]
            if pending.empty:
                st.info("No pending appointment requests.")
            else:
                st.dataframe(pending, use_container_width=True)
                st.markdown("**Approve / Reject Requests**")
                appt_id = st.selectbox("Select Appointment", pending["appointment_id"].tolist())
                new_status = st.selectbox("New Status", ["Confirmed","Rejected"], index=0)
                if st.button("Update Status"):
                    idx = appointments[appointments["appointment_id"]==appt_id].index[0]
                    temp_name = appointments.at[idx,"temp_patient_name"]
                    temp_mobile = appointments.at[idx,"temp_patient_mobile"]
                    temp_age = appointments.at[idx,"temp_patient_age"]
                    temp_gender = appointments.at[idx,"temp_patient_gender"]

                    # If confirmed, add to patients if temp_name exists
                    if new_status=="Confirmed" and temp_name:
                        new_patient_id = f"P{len(patients)+1:05d}"
                        row = {
                            "patient_id": new_patient_id,
                            "name": temp_name,
                            "mobile": temp_mobile,
                            "age": temp_age,
                            "gender": temp_gender
                        }
                        patients = pd.concat([patients, pd.DataFrame([row])], ignore_index=True)
                        patients.to_csv("data/patients.csv", index=False)
                        # Update appointment patient_id
                        appointments.at[idx,"patient_id"] = new_patient_id

                    appointments.at[idx,"status"] = new_status
                    appointments.to_csv("data/appointments.csv", index=False)

                    # ===== Notify Patient =====
                    patient_name = temp_name if temp_name else "Patient"
                    patient_mobile = temp_mobile if temp_mobile else "N/A"
                    if new_status=="Confirmed":
                        message = f"✅ Hello {patient_name}, your appointment (ID: {appt_id}) has been CONFIRMED. See you soon!"
                    else:
                        message = f"❌ Hello {patient_name}, your appointment (ID: {appt_id}) has been REJECTED. Please contact hospital."
                    st.info(f"Message sent to {patient_mobile}: {message}")

                    # Log notification
                    notifications = pd.DataFrame([{
                        "patient_id": appointments.at[idx,"patient_id"],
                        "mobile": patient_mobile,
                        "appointment_id": appt_id,
                        "status": new_status,
                        "message": message
                    }])
                    try:
                        existing = pd.read_csv("data/notifications.csv")
                        notifications = pd.concat([existing, notifications], ignore_index=True)
                    except FileNotFoundError:
                        pass
                    notifications.to_csv("data/notifications.csv", index=False)

        st.markdown("---")
        # ===== All Data =====
        with st.expander("All Data Tables", expanded=False):
            st.subheader("Patients")
            st.dataframe(patients, use_container_width=True)
            st.subheader("Doctors")
            st.dataframe(doctors, use_container_width=True)
            st.subheader("Appointments")
            st.dataframe(appointments, use_container_width=True)
            st.subheader("Admissions")
            st.dataframe(admissions, use_container_width=True)
            st.subheader("Billing")
            st.dataframe(billing, use_container_width=True)
