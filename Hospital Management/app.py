import os
import uuid
from datetime import datetime

import pandas as pd
import streamlit as st

# Tkinter for popup forms
import tkinter as tk
from tkinter import simpledialog, messagebox


# -----------------------------
# Configuration & Constants
# -----------------------------

DATA_DIR = "data"
PROFILE_DIR = "profiles"

PATIENTS_CSV = os.path.join(DATA_DIR, "patients.csv")
DOCTORS_CSV = os.path.join(DATA_DIR, "doctors.csv")
APPOINTMENTS_CSV = os.path.join(DATA_DIR, "appointments.csv")
BILLING_CSV = os.path.join(DATA_DIR, "billing.csv")

# Remote images – replace with your own if you like
HOSPITAL_LOGO_URL = "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=400&q=80"
BACKGROUND_IMAGE_URL = "https://images.unsplash.com/photo-1582719478250-cc5a1bfa3c9e?auto=format&fit=crop&w=1600&q=80"


# -----------------------------
# Utility Functions
# -----------------------------


def ensure_directories_and_files():
    """Ensure data directories and CSV files exist with correct columns."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(PROFILE_DIR, exist_ok=True)

    if not os.path.exists(PATIENTS_CSV):
        cols = [
            "patient_id",
            "name",
            "age",
            "gender",
            "phone",
            "disease",
            "admission_date",
            "status",
            "profile_image",
        ]
        pd.DataFrame(columns=cols).to_csv(PATIENTS_CSV, index=False)

    if not os.path.exists(DOCTORS_CSV):
        cols = ["doctor_id", "name", "specialization", "phone"]
        pd.DataFrame(columns=cols).to_csv(DOCTORS_CSV, index=False)

    if not os.path.exists(APPOINTMENTS_CSV):
        cols = [
            "appointment_id",
            "patient_id",
            "patient_name",
            "doctor_id",
            "doctor_name",
            "date",
            "time",
            "reason",
            "status",
        ]
        pd.DataFrame(columns=cols).to_csv(APPOINTMENTS_CSV, index=False)

    if not os.path.exists(BILLING_CSV):
        cols = [
            "bill_id",
            "patient_id",
            "patient_name",
            "amount",
            "status",
            "generated_on",
            "details",
        ]
        pd.DataFrame(columns=cols).to_csv(BILLING_CSV, index=False)


def load_data(path: str) -> pd.DataFrame:
    """Load CSV into DataFrame or return empty frame."""
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()


def save_data(df: pd.DataFrame, path: str):
    """Persist DataFrame to CSV."""
    df.to_csv(path, index=False)


def generate_id(prefix: str, existing_ids):
    """Generate incremental ID like PAT-0001 avoiding collisions."""
    num = 1
    existing_ids = set(str(x) for x in existing_ids)
    while True:
        candidate = f"{prefix}-{num:04d}"
        if candidate not in existing_ids:
            return candidate
        num += 1


def create_tk_root():
    """Create a hidden Tk root window for dialogs."""
    root = tk.Tk()
    root.withdraw()
    return root


def open_patient_popup() -> dict | None:
    """Open Tkinter popup dialogs to collect new patient data."""
    root = create_tk_root()
    try:
        messagebox.showinfo("Patient Registration", "Fill in patient details.", parent=root)

        name = simpledialog.askstring("Patient Name", "Enter patient name:", parent=root)
        if not name:
            return None

        age = simpledialog.askinteger("Age", "Enter age:", parent=root, minvalue=0, maxvalue=150)
        if age is None:
            return None

        gender = simpledialog.askstring("Gender", "Enter gender (Male/Female/Other):", parent=root)
        if not gender:
            return None

        phone = simpledialog.askstring("Phone", "Enter phone number:", parent=root)
        if not phone:
            return None

        disease = simpledialog.askstring("Disease", "Enter disease/diagnosis:", parent=root)
        if not disease:
            return None

        admission_date = simpledialog.askstring(
            "Admission Date",
            "Enter admission date (YYYY-MM-DD) or leave blank for today:",
            parent=root,
        )
        if not admission_date:
            admission_date = datetime.today().strftime("%Y-%m-%d")

        return {
            "name": name,
            "age": age,
            "gender": gender,
            "phone": phone,
            "disease": disease,
            "admission_date": admission_date,
        }
    finally:
        root.destroy()


def open_doctor_popup() -> dict | None:
    """Open Tkinter popup dialogs to collect new doctor data."""
    root = create_tk_root()
    try:
        messagebox.showinfo("Doctor Registration", "Fill in doctor details.", parent=root)

        name = simpledialog.askstring("Doctor Name", "Enter doctor name:", parent=root)
        if not name:
            return None

        spec = simpledialog.askstring("Specialization", "Enter specialization:", parent=root)
        if not spec:
            return None

        phone = simpledialog.askstring("Contact", "Enter contact number:", parent=root)
        if not phone:
            return None

        return {
            "name": name,
            "specialization": spec,
            "phone": phone,
        }
    finally:
        root.destroy()


def set_background():
    """Apply background image and glassmorphism styles."""
    page_bg_img = f"""
    <style>
    [data-testid="stAppViewContainer"] > .main {{
        background-image: url("{BACKGROUND_IMAGE_URL}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    [data-testid="stSidebar"] > div:first-child {{
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 50%, #0f766e 100%);
        color: white;
    }}
    .stMetric {{
        background-color: rgba(15, 23, 42, 0.85);
        border-radius: 16px;
        padding: 16px;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.6);
    }}
    .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 1.5rem;
    }}
    .glass-card {{
        background: rgba(15, 23, 42, 0.82);
        border-radius: 20px;
        padding: 18px 20px;
        box-shadow: 0 18px 45px rgba(15, 23, 42, 0.9);
        border: 1px solid rgba(148, 163, 184, 0.35);
        backdrop-filter: blur(22px);
        -webkit-backdrop-filter: blur(22px);
    }}
    .glass-card h2, .glass-card h3, .glass-card p, .glass-card label {{
        color: #e5e7eb !important;
    }}
    .glass-header {{
        font-size: 1.9rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #a855f7, #f97316);
        -webkit-background-clip: text;
        color: transparent;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }}
    .pill-badge {{
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        background: rgba(15, 118, 110, 0.16);
        color: #a5f3fc;
        font-size: 0.75rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }}
    </style>
    """
    st.markdown(page_bg_img, unsafe_allow_html=True)


# -----------------------------
# Dashboard & Pages
# -----------------------------


def show_dashboard(patients_df, doctors_df, appts_df, bills_df):
    """Render the main dashboard with statistics."""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="pill-badge">Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="glass-header">Hospital Control Center</div>', unsafe_allow_html=True)
    st.markdown(
        "<p>Live snapshot of your hospital operations: patients, doctors, appointments and billing activity.</p>",
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)
    total_patients = len(patients_df)
    active_patients = len(patients_df[patients_df["status"] == "Admitted"]) if not patients_df.empty else 0
    total_doctors = len(doctors_df)
    today = datetime.today().strftime("%Y-%m-%d")
    todays_appts = len(appts_df[appts_df["date"] == today]) if not appts_df.empty else 0
    total_billing = bills_df["amount"].sum() if not bills_df.empty else 0

    col1.metric("Total Patients", total_patients, help="All registered patients")
    col2.metric("Admitted Patients", active_patients, help="Currently admitted")
    col3.metric("Doctors", total_doctors, help="Registered doctors")
    col4.metric("Today's Appointments", todays_appts, help="Appointments scheduled for today")

    st.markdown("</div>", unsafe_allow_html=True)
    st.write("")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("Admissions by Disease")
        if not patients_df.empty:
            disease_counts = patients_df["disease"].value_counts().reset_index()
            disease_counts.columns = ["Disease", "Count"]
            st.bar_chart(disease_counts.set_index("Disease"))
        else:
            st.info("No patient data available.")
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("Billing Summary")
        if not bills_df.empty:
            st.metric("Total Billed Amount", f"₹ {total_billing:,.2f}")
            bills_by_status = bills_df["status"].value_counts().reset_index()
            bills_by_status.columns = ["Status", "Count"]
            st.dataframe(bills_by_status, use_container_width=True, hide_index=True)
        else:
            st.info("No billing data yet.")
        st.markdown("</div>", unsafe_allow_html=True)


def manage_patients():
    """Patient registration, filtering, viewing and profile uploads."""
    patients_df = load_data(PATIENTS_CSV)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    col_title, col_btn = st.columns([3, 1])
    with col_title:
        st.markdown('<div class="pill-badge">Patients</div>', unsafe_allow_html=True)
        st.markdown('<div class="glass-header">Patient Management</div>', unsafe_allow_html=True)
    with col_btn:
        if st.button("➕ Add New Patient (Popup)", use_container_width=True):
            popup_data = open_patient_popup()
            if popup_data:
                existing_ids = patients_df["patient_id"] if not patients_df.empty else []
                new_id = generate_id("PAT", existing_ids)
                new_row = {
                    "patient_id": new_id,
                    "name": popup_data["name"],
                    "age": popup_data["age"],
                    "gender": popup_data["gender"],
                    "phone": popup_data["phone"],
                    "disease": popup_data["disease"],
                    "admission_date": popup_data["admission_date"],
                    "status": "Admitted",
                    "profile_image": "",
                }
                patients_df = pd.concat([patients_df, pd.DataFrame([new_row])], ignore_index=True)
                save_data(patients_df, PATIENTS_CSV)
                st.success(f"Patient {popup_data['name']} registered with ID {new_id}.")

    st.write("")

    search = st.text_input("Search Patient by ID or Name")
    col_filters = st.columns(3)
    with col_filters[0]:
        disease_filter = st.selectbox(
            "Filter by Disease",
            options=["All"]
            + (
                sorted(patients_df["disease"].dropna().unique().tolist())
                if not patients_df.empty and "disease" in patients_df.columns
                else []
            ),
        )
    with col_filters[1]:
        gender_filter = st.selectbox(
            "Filter by Gender",
            options=["All"]
            + (
                sorted(patients_df["gender"].dropna().unique().tolist())
                if not patients_df.empty and "gender" in patients_df.columns
                else []
            ),
        )
    with col_filters[2]:
        status_filter = st.selectbox("Filter by Status", options=["All", "Admitted", "Discharged"])

    df_filtered = patients_df.copy()
    if not df_filtered.empty and search:
        mask = df_filtered["patient_id"].astype(str).str.contains(search, case=False) | df_filtered["name"].astype(
            str
        ).str.contains(search, case=False)
        df_filtered = df_filtered[mask]

    if disease_filter != "All" and "disease" in df_filtered.columns:
        df_filtered = df_filtered[df_filtered["disease"] == disease_filter]
    if gender_filter != "All" and "gender" in df_filtered.columns:
        df_filtered = df_filtered[df_filtered["gender"] == gender_filter]
    if status_filter != "All" and "status" in df_filtered.columns:
        df_filtered = df_filtered[df_filtered["status"] == status_filter]

    st.write("")
    st.dataframe(df_filtered, use_container_width=True, hide_index=True)

    if not patients_df.empty:
        csv_bytes = patients_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download All Patient Records as CSV",
            data=csv_bytes,
            file_name="patients_records.csv",
            mime="text/csv",
        )

    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Patient Profile Picture Upload")
    if patients_df.empty:
        st.info("No patients available. Please register at least one patient.")
    else:
        selected_patient = st.selectbox(
            "Select Patient",
            options=patients_df["patient_id"] + " - " + patients_df["name"],
        )
        file = st.file_uploader("Upload Profile Picture (PNG/JPG)", type=["png", "jpg", "jpeg"])
        if file and selected_patient:
            patient_id = selected_patient.split(" - ")[0]
            extension = os.path.splitext(file.name)[1]
            filename = f"{patient_id}_{uuid.uuid4().hex}{extension}"
            save_path = os.path.join(PROFILE_DIR, filename)
            with open(save_path, "wb") as f:
                f.write(file.getbuffer())

            patients_df.loc[patients_df["patient_id"] == patient_id, "profile_image"] = save_path
            save_data(patients_df, PATIENTS_CSV)
            st.success("Profile picture uploaded and linked to patient.")
            st.image(save_path, caption=f"Profile Image for {selected_patient}", width=160)

    st.markdown("</div>", unsafe_allow_html=True)


def manage_doctors():
    """Doctor management and filtering."""
    doctors_df = load_data(DOCTORS_CSV)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    col_title, col_btn = st.columns([3, 1])
    with col_title:
        st.markdown('<div class="pill-badge">Doctors</div>', unsafe_allow_html=True)
        st.markdown('<div class="glass-header">Doctor Management</div>', unsafe_allow_html=True)
    with col_btn:
        if st.button("➕ Add New Doctor (Popup)", use_container_width=True):
            popup_data = open_doctor_popup()
            if popup_data:
                existing_ids = doctors_df["doctor_id"] if not doctors_df.empty else []
                new_id = generate_id("DOC", existing_ids)
                new_row = {
                    "doctor_id": new_id,
                    "name": popup_data["name"],
                    "specialization": popup_data["specialization"],
                    "phone": popup_data["phone"],
                }
                doctors_df = pd.concat([doctors_df, pd.DataFrame([new_row])], ignore_index=True)
                save_data(doctors_df, DOCTORS_CSV)
                st.success(f"Doctor {popup_data['name']} added with ID {new_id}.")

    st.write("")
    search = st.text_input("Search Doctor by ID or Name")
    spec_filter = st.selectbox(
        "Filter by Specialization",
        options=["All"]
        + (
            sorted(doctors_df["specialization"].dropna().unique().tolist())
            if not doctors_df.empty and "specialization" in doctors_df.columns
            else []
        ),
    )

    df_filtered = doctors_df.copy()
    if not df_filtered.empty and search:
        mask = df_filtered["doctor_id"].astype(str).str.contains(search, case=False) | df_filtered["name"].astype(
            str
        ).str.contains(search, case=False)
        df_filtered = df_filtered[mask]
    if spec_filter != "All" and "specialization" in df_filtered.columns:
        df_filtered = df_filtered[df_filtered["specialization"] == spec_filter]

    st.write("")
    st.dataframe(df_filtered, use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)


def manage_appointments():
    """Appointment booking and list with filters."""
    patients_df = load_data(PATIENTS_CSV)
    doctors_df = load_data(DOCTORS_CSV)
    appts_df = load_data(APPOINTMENTS_CSV)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="pill-badge">Appointments</div>', unsafe_allow_html=True)
    st.markdown('<div class="glass-header">Appointment Booking</div>', unsafe_allow_html=True)

    if patients_df.empty or doctors_df.empty:
        st.warning("You need at least one patient and one doctor to book an appointment.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            patient_choice = st.selectbox(
                "Select Patient",
                options=patients_df["patient_id"] + " - " + patients_df["name"],
            )
            date = st.date_input("Appointment Date", datetime.today())
            time = st.time_input("Appointment Time")
        with col2:
            doctor_choice = st.selectbox(
                "Select Doctor",
                options=doctors_df["doctor_id"] + " - " + doctors_df["name"],
            )
            reason = st.text_area("Reason / Notes")

        if st.button("Book Appointment", use_container_width=True):
            existing_ids = appts_df["appointment_id"] if not appts_df.empty else []
            app_id = generate_id("APT", existing_ids)

            patient_id, patient_name = patient_choice.split(" - ", 1)
            doctor_id, doctor_name = doctor_choice.split(" - ", 1)

            new_row = {
                "appointment_id": app_id,
                "patient_id": patient_id,
                "patient_name": patient_name,
                "doctor_id": doctor_id,
                "doctor_name": doctor_name,
                "date": date.strftime("%Y-%m-%d"),
                "time": time.strftime("%H:%M"),
                "reason": reason,
                "status": "Scheduled",
            }
            appts_df = pd.concat([appts_df, pd.DataFrame([new_row])], ignore_index=True)
            save_data(appts_df, APPOINTMENTS_CSV)
            st.success(f"Appointment {app_id} booked successfully.")

    st.write("")

    st.subheader("Appointments List")
    if appts_df.empty:
        st.info("No appointments yet.")
    else:
        date_filter = st.date_input("Filter by Date (optional)", value=None, key="appt_date_filter")
        status_filter = st.selectbox("Filter by Status", options=["All", "Scheduled", "Completed", "Cancelled"])

        df_filtered = appts_df.copy()
        if date_filter:
            df_filtered = df_filtered[df_filtered["date"] == date_filter.strftime("%Y-%m-%d")]
        if status_filter != "All":
            df_filtered = df_filtered[df_filtered["status"] == status_filter]

        st.dataframe(df_filtered, use_container_width=True, hide_index=True)

    st.markdown("</div>", unsafe_allow_html=True)


def manage_billing_and_discharge():
    """Billing generation, listing and patient discharge."""
    patients_df = load_data(PATIENTS_CSV)
    bills_df = load_data(BILLING_CSV)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="pill-badge">Billing</div>', unsafe_allow_html=True)
    st.markdown('<div class="glass-header">Billing & Discharge</div>', unsafe_allow_html=True)

    if patients_df.empty:
        st.info("No patients available.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    admitted_patients = patients_df[patients_df["status"] == "Admitted"] if "status" in patients_df.columns else pd.DataFrame()
    if admitted_patients.empty:
        st.info("No currently admitted patients.")
    else:
        selected = st.selectbox(
            "Select Patient for Billing / Discharge",
            options=admitted_patients["patient_id"] + " - " + admitted_patients["name"],
        )
        amount = st.number_input("Bill Amount (₹)", min_value=0.0, step=100.0)
        details = st.text_area("Billing Details / Notes")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Generate Bill", use_container_width=True):
                if amount <= 0:
                    st.error("Please enter a valid amount.")
                else:
                    existing_ids = bills_df["bill_id"] if not bills_df.empty else []
                    bill_id = generate_id("BILL", existing_ids)

                    patient_id, patient_name = selected.split(" - ", 1)
                    new_row = {
                        "bill_id": bill_id,
                        "patient_id": patient_id,
                        "patient_name": patient_name,
                        "amount": amount,
                        "status": "Pending",
                        "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "details": details,
                    }
                    bills_df = pd.concat([bills_df, pd.DataFrame([new_row])], ignore_index=True)
                    save_data(bills_df, BILLING_CSV)
                    st.success(f"Bill {bill_id} generated for {patient_name}.")

        with col2:
            if st.button("Discharge Patient", use_container_width=True):
                patient_id = selected.split(" - ")[0]
                if "status" in patients_df.columns:
                    patients_df.loc[patients_df["patient_id"] == patient_id, "status"] = "Discharged"
                    save_data(patients_df, PATIENTS_CSV)
                    st.success("Patient discharged successfully.")
                else:
                    st.error("Patient status column missing; cannot discharge.")

    st.write("")
    st.subheader("Billing Records")
    if bills_df.empty:
        st.info("No billing records yet.")
    else:
        status_filter = st.selectbox("Filter Bills by Status", options=["All", "Pending", "Paid"])
        df_filtered = bills_df.copy()
        if status_filter != "All":
            df_filtered = df_filtered[df_filtered["status"] == status_filter]
        st.dataframe(df_filtered, use_container_width=True, hide_index=True)

    st.markdown("</div>", unsafe_allow_html=True)


# -----------------------------
# Streamlit App Entry Point
# -----------------------------


def main():
    """Main entry point for Streamlit app."""
    st.set_page_config(
        page_title="Hospital Management System",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    ensure_directories_and_files()
    set_background()

    with st.sidebar:
        st.image(HOSPITAL_LOGO_URL, caption="CityCare Hospital", use_column_width=True)
        st.markdown(
            "<h2 style='color:white;margin-top:0.5rem;'>Hospital Suite</h2>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='color:#cbd5f5;'>Modern hospital management dashboard with live statistics and colorful interface.</p>",
            unsafe_allow_html=True,
        )

        menu = st.radio(
            "Navigation",
            options=["Dashboard", "Patients", "Doctors", "Appointments", "Billing"],
            index=0,
            key="main_menu",
        )

        st.markdown("---")
        st.markdown(
            "<p style='color:#94a3b8;font-size:0.8rem;'>Tip: Popups for adding patients and doctors will appear as native Tkinter windows on your machine.</p>",
            unsafe_allow_html=True,
        )

    patients_df = load_data(PATIENTS_CSV)
    doctors_df = load_data(DOCTORS_CSV)
    appts_df = load_data(APPOINTMENTS_CSV)
    bills_df = load_data(BILLING_CSV)

    if menu == "Dashboard":
        show_dashboard(patients_df, doctors_df, appts_df, bills_df)
    elif menu == "Patients":
        manage_patients()
    elif menu == "Doctors":
        manage_doctors()
    elif menu == "Appointments":
        manage_appointments()
    elif menu == "Billing":
        manage_billing_and_discharge()


if __name__ == "__main__":
    main()

