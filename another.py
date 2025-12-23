import streamlit as st
import requests
from datetime import datetime, timedelta
from msal import ConfidentialClientApplication
import pandas as pd

# Page config
st.set_page_config(page_title="Outlook Calendar Fetcher", layout="wide")

# Title
st.title("📅 Outlook Calendar Event Fetcher")
st.markdown("Fetch and display your Outlook calendar events for a specific date range")

# Sidebar for authentication
with st.sidebar:
    st.header("🔐 Microsoft Azure Credentials")
    st.markdown("Get these from [Azure Portal](https://portal.azure.com)")
    
    client_id = st.text_input("Client ID", type="password", help="Azure App Client ID")
    client_secret = st.text_input("Client Secret", type="password", help="Azure App Client Secret")
    tenant_id = st.text_input("Tenant ID", type="password", help="Azure Tenant ID")
    user_email = st.text_input("User Email", help="Outlook email address")

# Main content
col1, col2 = st.columns(2)

with col1:
    from_date = st.date_input(
        "From Date",
        value=datetime.now().date(),
        help="Start date for calendar events"
    )

with col2:
    to_date = st.date_input(
        "To Date",
        value=(datetime.now() + timedelta(days=7)).date(),
        help="End date for calendar events"
    )

# Validate date range
if from_date > to_date:
    st.error("⚠️ 'From Date' must be before 'To Date'")

# Function to get access token
def get_access_token(client_id, client_secret, tenant_id):
    """Authenticate and get access token using MSAL"""
    try:
        authority = f"https://login.microsoftonline.com/{tenant_id}"
        app = ConfidentialClientApplication(
            client_id,
            authority=authority,
            client_credential=client_secret
        )
        
        # Get token for Microsoft Graph
        result = app.acquire_token_for_client(
            scopes=["https://graph.microsoft.com/.default"]
        )
        
        if "access_token" in result:
            return result["access_token"]
        else:
            st.error(f"Authentication failed: {result.get('error_description', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"Authentication error: {str(e)}")
        return None

# Function to fetch calendar events
def fetch_calendar_events(access_token, user_email, start_date, end_date):
    """Fetch calendar events from Microsoft Graph API"""
    try:
        # Format dates for API (ISO 8601)
        start_datetime = f"{start_date}T00:00:00Z"
        end_datetime = f"{end_date}T23:59:59Z"
        
        # Graph API endpoint
        url = f"https://graph.microsoft.com/v1.0/users/{user_email}/calendar/calendarView"
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        params = {
            "startDateTime": start_datetime,
            "endDateTime": end_datetime,
            "$select": "subject,start,end,location,organizer,attendees,bodyPreview",
            "$orderby": "start/dateTime"
        }
        
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 200:
            return response.json().get("value", [])
        else:
            st.error(f"API Error {response.status_code}: {response.text}")
            return None
    except Exception as e:
        st.error(f"Error fetching events: {str(e)}")
        return None

# Function to format events for display
def format_events(events):
    """Convert events to pandas DataFrame"""
    if not events:
        return pd.DataFrame()
    
    formatted_events = []
    for event in events:
        formatted_events.append({
            "Subject": event.get("subject", "No Subject"),
            "Start": event.get("start", {}).get("dateTime", "N/A"),
            "End": event.get("end", {}).get("dateTime", "N/A"),
            "Location": event.get("location", {}).get("displayName", "No Location"),
            "Organizer": event.get("organizer", {}).get("emailAddress", {}).get("name", "Unknown"),
            "Preview": event.get("bodyPreview", "")[:100] + "..." if event.get("bodyPreview") else ""
        })
    
    return pd.DataFrame(formatted_events)

# Fetch button
if st.button("🔍 Fetch Calendar Events", type="primary", use_container_width=True):
    # Validate inputs
    if not all([client_id, client_secret, tenant_id, user_email]):
        st.warning("⚠️ Please fill in all authentication credentials in the sidebar")
    else:
        with st.spinner("Authenticating and fetching events..."):
            # Get access token
            access_token = get_access_token(client_id, client_secret, tenant_id)
            
            if access_token:
                st.success("✅ Authentication successful!")
                
                # Fetch events
                events = fetch_calendar_events(
                    access_token, 
                    user_email, 
                    from_date.isoformat(), 
                    to_date.isoformat()
                )
                
                if events is not None:
                    if len(events) == 0:
                        st.info("📭 No events found in the selected date range")
                    else:
                        st.success(f"✅ Found {len(events)} event(s)")
                        
                        # Display events in a table
                        df = format_events(events)
                        st.dataframe(
                            df,
                            use_container_width=True,
                            hide_index=True
                        )
                        
                        # Download button
                        csv = df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download as CSV",
                            data=csv,
                            file_name=f"calendar_events_{from_date}_to_{to_date}.csv",
                            mime="text/csv"
                        )

# Instructions
with st.expander("📖 Setup Instructions"):
    st.markdown("""
    ### How to Set Up Azure App Registration:
    
    1. Go to [Azure Portal](https://portal.azure.com)
    2. Navigate to **Azure Active Directory** → **App registrations** → **New registration**
    3. Register your app with a name
    4. Copy the **Application (client) ID** and **Directory (tenant) ID**
    5. Go to **Certificates & secrets** → Create a new **Client secret** and copy it
    6. Go to **API permissions** → Add permission → Microsoft Graph → Application permissions
    7. Add **Calendars.Read** permission
    8. Click **Grant admin consent**
    
    ### Required Permissions:
    - `Calendars.Read` (Application permission)
    
    ### Note:
    This uses **application permissions** (not delegated), so it can access any user's calendar in your organization.
    """)