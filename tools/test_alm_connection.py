import os
import requests
from requests.auth import HTTPBasicAuth
import sys

def test_jira_connection(domain, email, api_token):
    print(f"Testing Jira connection to {domain}...")
    url = f"{domain}/rest/api/3/myself"
    try:
        response = requests.get(
            url,
            auth=HTTPBasicAuth(email, api_token),
            headers={"Accept": "application/json"}
        )
        if response.status_code == 200:
            print("âœ… Jira Connection Successful!")
            return {"status": "success", "message": "Jira Connection Successful!"}
        else:
            print(f"âŒ Jira Connection Failed. Status: {response.status_code}")
            return {"status": "error", "message": f"Jira Connection Failed. Status: {response.status_code}"}
    except Exception as e:
        print(f"âŒ Error connecting to Jira: {e}")
        return {"status": "error", "message": f"Error connecting to Jira: {e}"}

if __name__ == "__main__":
    domain = os.environ.get("JIRA_DOMAIN")
    email = os.environ.get("JIRA_EMAIL")
    token = os.environ.get("JIRA_API_TOKEN")
    
    if not (domain and email and token):
        print("âš ï¸ JIRA credentials not fully provided in env vars. (Normal for dynamic UI testing).")
        sys.exit(0)
        
    test_jira_connection(domain, email, token)
