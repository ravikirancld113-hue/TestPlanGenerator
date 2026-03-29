import os
import sys
import requests
from requests.auth import HTTPBasicAuth
import json

def upload_attachment(domain, email, api_token, issue_key, file_path):
    url = f"{domain}/rest/api/3/issue/{issue_key}/attachments"
    
    if not os.path.exists(file_path):
        return {"status": "error", "message": f"File not found: {file_path}"}
        
    headers = {
        "X-Atlassian-Token": "no-check",
        "Accept": "application/json"
    }
    
    try:
        with open(file_path, "rb") as f:
            files = {"file": (os.path.basename(file_path), f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
            response = requests.post(
                url,
                auth=HTTPBasicAuth(email, api_token),
                headers=headers,
                files=files
            )
            
        if response.status_code == 200:
            return {"status": "success"}
        else:
            return {"status": "error", "message": f"Jira Upload Error [{response.status_code}]: {response.text}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(json.dumps({"status": "error", "message": "Missing arguments"}))
        sys.exit(1)
        
    issue_key = sys.argv[1]
    file_path = sys.argv[2]
    
    domain = os.environ.get("JIRA_DOMAIN")
    email = os.environ.get("JIRA_EMAIL")
    token = os.environ.get("JIRA_API_TOKEN")
    
    res = upload_attachment(domain, email, token, issue_key, file_path)
    print(json.dumps(res))
