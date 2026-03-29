import os
import requests
from requests.auth import HTTPBasicAuth
import sys
import json

def extract_text_from_adf(node):
    """Recursively extract plain text from Atlassian Document Format (ADF) JSON."""
    if not node: return ""
    if isinstance(node, str): return node
    if isinstance(node, list): return " ".join(extract_text_from_adf(n) for n in node)
    if isinstance(node, dict):
        if node.get("text"): return node["text"]
        content = node.get("content", [])
        return " ".join(extract_text_from_adf(c) for c in content)
    return ""

def fetch_jira_issue(domain, email, api_token, issue_key):
    url = f"{domain}/rest/api/3/issue/{issue_key}"
    try:
        response = requests.get(
            url,
            auth=HTTPBasicAuth(email, api_token),
            headers={"Accept": "application/json"}
        )
        if response.status_code == 200:
            data = response.json()
            fields = data.get("fields", {})
            summary = fields.get("summary", "")
            
            # 1. Get raw description
            description = extract_text_from_adf(fields.get("description", "")).strip()
            
            # 2. Robustly find Acceptance Criteria (search by field common names)
            acceptance_criteria = ""
            # Try common IDs first
            for fid in ["customfield_10016", "customfield_10014", "customfield_10015", "customfield_10011"]:
                if fields.get(fid):
                    val = fields[fid]
                    acceptance_criteria = extract_text_from_adf(val).strip() if isinstance(val, dict) else str(val)
                    if acceptance_criteria: break
            
            # If still empty, search all fields for a "Acceptance Criteria" label (requires field metadata check)
            # For now, we'll suggest the LLM to scan the description if AC is missing
            
            return {
                "status": "success",
                "summary": summary,
                "description": description,
                "acceptance_criteria": acceptance_criteria
            }
        else:
            if response.status_code == 404:
                return {"status": "error", "message": "JIRA ID doesn't exist, please check.."}
            return {"status": "error", "message": f"Status: {response.status_code}, {response.text}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)
    issue_key = sys.argv[1]
    domain = os.environ.get("JIRA_DOMAIN")
    email = os.environ.get("JIRA_EMAIL")
    token = os.environ.get("JIRA_API_TOKEN")
    result = fetch_jira_issue(domain, email, token, issue_key)
    print(json.dumps(result))
