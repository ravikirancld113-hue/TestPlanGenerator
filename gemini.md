# 🌟 Project Constitution (gemini.md)

## 🎯 North Star
An Intelligent Test Plan Creator Agent with a dynamic UI that allows users to connect to ALM tools (Jira, ADO) and LLMs (GROQ, Ollama), fetch user stories via IDs, and generate comprehensive Test Plans based on a given DOCX template.

## 💾 Data Schema

### Input Payload Schema
```json
{
  "sourceConnection": {
    "platform": "Jira | ADO",
    "authDetails": "keys/tokens",
    "url": "string"
  },
  "llmConnection": {
    "provider": "GROQ | Ollama | OpenAI",
    "model": "string",
    "apiKey": "string",
    "url": "string (for Ollama)"
  },
  "requestDetails": {
    "ticketId": "string (e.g., JIRA-123)",
    "additionalContext": "string",
    "templatePath": "string (path to .docx)"
  }
}
```

### Output Payload Schema
```json
{
  "status": "success | failure",
  "generatedTestPlanPath": "string",
  "summary": "string"
}
```

## 📜 Architectural Invariants & Behavioral Rules
1. **Never guess business logic** - explicitly extract requirements from the fetched ALM ticket.
2. **Deterministic execution** - separate API fetching tools, template parsing tools, and LLM generation tools.
3. **Verify connections first** - Provide a "Test Connection" script/method before running the full pipeline.
