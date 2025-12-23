import pandas as pd
from datetime import datetime
from celery_app import celery_app
from rag.llm_chain import get_expiry_and_rules

FILE_PATH = "data/company_compliances.xlsx"

@celery_app.task
def validate_and_update_compliances():
    df = pd.read_excel(FILE_PATH)

    for idx, row in df.iterrows():
        compliance = row["Compliance Name"]

        # 1️⃣ If expiry missing → auto-discover
        if pd.isna(row["Expiry Date"]) or row["Expiry Date"] == "":
            expiry, rules = get_expiry_and_rules(compliance)

            df.at[idx, "Expiry Date"] = expiry
            df.at[idx, "Status"] = "Active"
            df.at[idx, "Last Verified"] = datetime.today()

            df.at[idx, "Current Rules"] = rules

        # 2️⃣ If expiry exists → re-validate rules
        else:
            _, new_rules = get_expiry_and_rules(compliance)
            old_rules = row.get("Current Rules", "")

            if old_rules and new_rules != old_rules:
                df.at[idx, "Change Detected"] = "Yes"
                df.at[idx, "Current Rules"] = new_rules
                trigger_change_notification.delay(compliance)

    df.to_excel(FILE_PATH, index=False)
