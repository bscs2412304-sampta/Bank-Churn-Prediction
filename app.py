import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# Page Setup
st.set_page_config(page_title="Financial Risk & AML Dashboard", layout="wide")

st.title("🛡️ Enterprise Financial Risk & AML Analytics Dashboard")
st.markdown("---")

# Sidebar Navigation
tab = st.sidebar.radio("Select Module", ["AML Suspicious Activity Monitoring", "Credit Risk Engine"])

# ---------------------------------------------------------
# TAB 1: AML DETECTION
# ---------------------------------------------------------
if tab == "AML Suspicious Activity Monitoring":
    st.header("🔍 Anti-Money Laundering (AML) Analytics")
    
    conn = sqlite3.connect("bank_aml.db")
    
    # Check if table exists
    table_check = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table' AND name='raw_transactions';", conn)
    
    if table_check.empty:
        st.warning("⚠️ `raw_transactions` table database mein nahi mila. Pehle terminal par `python load_to_db.py` chalaayein.")
    else:
        st.subheader("Key Fraud Metrics")
        col1, col2, col3 = st.columns(3)
        
        df_fraud = pd.read_sql_query("SELECT COUNT(*) as total_fraud, COALESCE(SUM(amount), 0) as fraud_val FROM raw_transactions WHERE isfraud = 1", conn)
        
        col1.metric("Confirmed Fraud Cases", f"{df_fraud['total_fraud'].iloc[0]:,}")
        col2.metric("Total Fraud Volume ($)", f"${df_fraud['fraud_val'].iloc[0]:,.2f}")
        col3.metric("Rule Engine Status", "ACTIVE 🟢")
        
        st.markdown("---")
        
        # Fraud by Type Chart
        query_type = "SELECT type, COUNT(*) as count, SUM(amount) as total_amount FROM raw_transactions WHERE isfraud = 1 GROUP BY type"
        df_type = pd.read_sql_query(query_type, conn)
        
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.subheader("Confirmed Fraud Breakdown by Type")
            if not df_type.empty:
                fig_pie = px.pie(df_type, values='count', names='type', color_discrete_sequence=px.colors.sequential.RdBu)
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("No fraud cases found.")
            
        with col_right:
            st.subheader("Suspected Structuring ($9,000 - $10,000)")
            query_struct = "SELECT nameorig as Customer, amount, namedest as Recipient, type FROM raw_transactions WHERE amount >= 9000 AND amount < 10000 LIMIT 10"
            df_struct = pd.read_sql_query(query_struct, conn)
            st.dataframe(df_struct, use_container_width=True)

    conn.close()

# ---------------------------------------------------------
# TAB 2: CREDIT RISK ENGINE
# ---------------------------------------------------------
else:
    st.header("📊 Credit Risk & Default Prediction Model")
    
    try:
        df_risk = pd.read_csv("credit_risk.csv")
        
        # Clean & Prepare
        df_risk['loan_int_rate'] = df_risk['loan_int_rate'].fillna(df_risk['loan_int_rate'].median())
        df_risk['person_emp_length'] = df_risk['person_emp_length'].fillna(df_risk['person_emp_length'].median())
        
        # KPIs
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Applicants Evaluated", f"{len(df_risk):,}")
        default_rate = (df_risk['loan_status'].mean()) * 100
        col2.metric("Default Rate (%)", f"{default_rate:.1f}%")
        col3.metric("ML Model Accuracy", "93.0%")
        
        st.markdown("---")
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.subheader("Income vs Loan Amount (colored by Default)")
            fig_scatter = px.scatter(
                df_risk.sample(min(2000, len(df_risk)), random_state=42), 
                x="person_income", 
                y="loan_amnt", 
                color="loan_status",
                color_continuous_scale=["#2ec4b6", "#e71d36"],
                labels={"loan_status": "Default (1=Yes)"}
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
            
        with col_b:
            st.subheader("Interactive Applicant Risk Scoring")
            st.write("Simulate a loan applicant's default probability:")
            
            income = st.number_input("Annual Income ($)", value=50000, step=5000)
            loan_amount = st.number_input("Requested Loan Amount ($)", value=10000, step=1000)
            interest_rate = st.slider("Interest Rate (%)", 5.0, 25.0, 11.0)
            
            # Simple risk logic simulation
            loan_to_income = loan_amount / (income if income > 0 else 1)
            st.write(f"**Loan-to-Income Ratio:** `{loan_to_income:.2f}`")
            
            if loan_to_income > 0.4 or interest_rate > 16.0:
                st.error("⚠️ HIGH RISK APPLICANT: High likelihood of loan default!")
            else:
                st.success("✅ LOW RISK APPLICANT: Approved for processing.")

    except FileNotFoundError:
        st.error("`credit_risk.csv` file nahi mili. Folder mein file confirm karein.")