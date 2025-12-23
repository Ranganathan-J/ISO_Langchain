import streamlit as st
import pandas as pd
from datetime import date
import os

FILE_PATH = "data/company_compliances.xlsx"

st.set_page_config(page_title="Compliance Registration", layout="centered")

st.title("📋 Compliance Registration")
st.write("Register company compliances. Expiry will be validated automatically.")

with st.form("compliance_form"):
    compliance_name = st.text_input("Compliance Name *")
    authority = st.text_input("Regulatory Authority (India) *")
    state = st.text_input("State (if applicable)")

    issue_date = st.date_input("Issue Date", value=date.today())

    expiry_date = st.date_input(
        "Expiry Date (Optional – system can auto-detect)",
        value=None
    )

    owner = st.text_input("Responsible Owner / Team")
    remarks = st.text_area("Remarks")

    submit = st.form_submit_button("Submit Compliance")

if submit:
    if not compliance_name or not authority:
        st.error("Compliance Name and Authority are required.")
    else:
        new_data = {
            "Compliance Name": compliance_name,
            "Authority": authority,
            "State": state,
            "Issue Date": issue_date,
            "Expiry Date": expiry_date if expiry_date else "",
            "Owner": owner,
            "Remarks": remarks,
            "Status": "Pending Validation",
            "Last Verified": ""
        }

        df_new = pd.DataFrame([new_data])

        os.makedirs("data", exist_ok=True)

        if os.path.exists(FILE_PATH):
            df_existing = pd.read_excel(FILE_PATH)
            df_final = pd.concat([df_existing, df_new], ignore_index=True)
        else:
            df_final = df_new

        df_final.to_excel(FILE_PATH, index=False)

        st.success("✅ Compliance registered. Expiry will be auto-validated.")

st.divider()
st.subheader("📊 Registered Compliances")

if os.path.exists(FILE_PATH):
    df = pd.read_excel(FILE_PATH)
    st.dataframe(df, use_container_width=True)
else:
    st.info("No compliances registered yet.")
