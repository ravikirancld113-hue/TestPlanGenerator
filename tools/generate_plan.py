import sys
import json
import os
import requests

def call_groq(api_key, model, prompt):
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    data = {"model": model, "messages": [{"role": "system", "content": "You are a Senior QA Architect. Output strictly valid JSON."}, {"role": "user", "content": prompt}], "response_format": {"type": "json_object"}}
    resp = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data)
    if resp.status_code == 200: return resp.json()["choices"][0]["message"]["content"]
    raise Exception(f"GROQ Error: {resp.text}")

def call_ollama(base_url, model, prompt):
    data = {"model": model, "prompt": prompt, "format": "json", "stream": False, "system": "You are a Senior QA Architect. Output strictly valid JSON."}
    resp = requests.post(f"{base_url}/api/generate", json=data)
    if resp.status_code == 200: return resp.json()["response"]
    raise Exception(f"Ollama Error: {resp.text}")

if __name__ == "__main__":
    input_data = sys.stdin.read()
    try:
        config = json.loads(input_data)
        provider, model, ticket_id = config.get("provider", "Ollama"), config.get("model", "gemma3:1b"), config.get("ticket_id", "")
        summary, description, ac = config.get("jira_summary", ""), config.get("jira_description", ""), config.get("acceptance_criteria", "")

        # Use description if AC is missing
        source_ac = ac if ac else description

        prompt = f"""
Generate a BRIEF, highly readable Software Test Plan for Jira Ticket {ticket_id}.
Base all testing logic on these EXACT Acceptance Criteria:
{source_ac}

INSTRUCTIONS:
- Use clean bullet points. 
- Be professional but concise (Brief).
- No generic filler.

Return JSON with these EXACT keys:
1. "Objective ": "Short paragraph on what this specific ticket achieves.",
2. "Scope": "Verbatim list of the exact Acceptance Criteria being tested.",
3. "Test Strategy": "3-5 high-impact test scenarios mapping directly to the AC.",
4. "Inclusions": "Key features/components affected.",
5. "Test Environments": "Specific browsers/OS required.",
6. "Tools": "Testing tools to be used.",
7. "Risks and Mitigations": "1-2 specific risks for this ticket."

Return ONLY the JSON.
"""

        if provider.lower() == "groq":
            key = os.environ.get("GROQ_API_KEY")
            result_str = call_groq(key, model, prompt)
        else:
            url = os.environ.get("OLLAMA_URL", "http://localhost:11434")
            result_str = call_ollama(url, model, prompt)

        print(json.dumps({"status": "success", "data": json.loads(result_str)}))
    except Exception as e:
        print(json.dumps({"status": "error", "message": str(e)}))
