import streamlit as st
import joblib
import json
import os
import pandas as pd
import matplotlib.pyplot as plt
import uuid

# ================= MODEL =================
model = joblib.load("model.pkl")

# ================= DATA FILE =================
DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

data = load_data()

# ================= PAGE CONFIG =================
st.set_page_config(page_title="AI Loan System", layout="wide")
# ================= LOGIN PAGE =================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.markdown("""
    <h1 style='text-align:center; color:white;'>
    🏦 Right Bank Login
    </h1>

    <p style='text-align:center; color:#cbd5e1;'>
    Smart Credit Decisions Powered by AI
    </p>
    """, unsafe_allow_html=True)

    username = st.text_input("👤 Username")
    password = st.text_input("🔒 Password", type="password")

    if st.button("Login"):

        if username == "admin" and password == "1234":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("❌ Invalid Username or Password")

    st.stop()

st.title("🏦 AI Loan Approval System")
st.markdown("""
<h3 style='text-align:center; color:#cbd5e1; margin-top:-10px;'>
Right Bank
</h3>

<p style='text-align:center; color:#94a3b8;'>
Smart Credit Decisions Powered by AI
</p>
""", unsafe_allow_html=True)

# ================= BACKGROUND =================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #1e293b, #0b1220);
}
h1, h2, h3 {
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ================= SESSION STATE =================
if "page" not in st.session_state:
    st.session_state.page = "form"

if "result" not in st.session_state:
    st.session_state.result = None

if "risk" not in st.session_state:
    st.session_state.risk = None


# ================= FORM =================
st.subheader("🧾 Loan Application Form")

col1, col2, col3 = st.columns(3)

with col1:
    name = st.text_input("Name")
    age = st.number_input("Age", 18, 100)

with col2:
    income = st.number_input("Income")
    loan = st.number_input("Loan Amount")

with col3:
    credit = st.number_input("Credit Score", 300, 900)

predict = st.button("🔍 Predict Loan Status")

# ================= PREDICTION =================
if predict:

    pred = model.predict([[age, income, loan, credit]])
    result = "Loan Approved" if pred[0] == 1 else "Loan Rejected"

    if credit >= 750:
        risk = "Low"
    elif credit >= 600:
        risk = "Medium"
    else:
        risk = "High"

    st.session_state.result = result
    st.session_state.risk = risk

    data.append({
        "id": str(uuid.uuid4()),
        "name": name,
        "age": age,
        "income": income,
        "loan": loan,
        "credit": credit,
        "result": result,
        "risk": risk
    })

    save_data(data)

    st.success(f"Result: {result}")
    st.info(f"Risk Level: {risk}")


df = pd.DataFrame(data)

# ================= ACTION BUTTONS =================
if st.session_state.result:

    st.markdown("---")
    st.subheader("⚡ Analysis Panel")

    col1, col2, col3 = st.columns(3)

    if col1.button("📊 Live Dashboard"):
        st.session_state.page = "dashboard"

    if col2.button("📋 History"):
        st.session_state.page = "history"

    if col3.button("📈 Risk Analysis"):
        st.session_state.page = "risk"


# ================= DASHBOARD =================
if st.session_state.page == "dashboard":

    st.subheader("📊 Live Dashboard")

    if len(df) > 0:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Applications", len(df))
        col2.metric("Loans Approved", len(df[df["result"] == "Loan Approved"]))
        col3.metric("Loans Rejected", len(df[df["result"] == "Loan Rejected"]))

        st.bar_chart(df["result"].value_counts())
        st.bar_chart(df["risk"].value_counts())


# ================= HISTORY =================
if st.session_state.page == "history":
    st.subheader("📋 History")
    st.dataframe(df, use_container_width=True)


# ================= RISK ANALYSIS (FIXED VISUALS) =================
if st.session_state.page == "risk":

    st.subheader("📈 Risk Analysis")

    st.bar_chart(df["risk"].value_counts())

    # ---------------- CREDIT SCORE (SMALL) ----------------
    st.subheader("Credit Score Distribution")

    fig, ax = plt.subplots(figsize=(2.0, 1.2))  # VERY SMALL

    ax.hist(df["credit"], bins=5, color="skyblue", edgecolor="black")

    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(labelsize=6)

    st.pyplot(fig, use_container_width=False)

    # ---------------- PIE CHART (SMALL + CLEAN) ----------------
    st.subheader("Income vs Loan Pattern")

    low = len(df[df["income"] < 30000])
    mid = len(df[(df["income"] >= 30000) & (df["income"] < 70000)])
    high = len(df[df["income"] >= 70000])

    values = [low, mid, high]

    fig2, ax2 = plt.subplots(figsize=(1.8, 1.8))  # SMALL PIE

    ax2.pie(values)  # NO LABELS, NO % TEXT

    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_frame_on(False)

    st.pyplot(fig2, use_container_width=False)
    st.markdown("""
### 📊 Meaning of Pie Chart Colors

🟠 **Orange → Low Income (< 30,000)**  
🔵 **Blue → Medium Income (30,000 - 70,000)**  
🟢 **Green → High Income (> 70,000)**  

""")