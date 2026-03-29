# LLM Generation SOP

**Goal:** Given a Jira User Story JSON, prompt the LLM to output key insights (e.g., Test Scenarios, Pre-conditions) that map perfectly to the template placeholders.
**Input:** `user_story_json`, `llm_provider`, `llm_api_key`, `model`
**Output:** A JSON dictionary mapping `{{PLACEHOLDER_NAME}}` to the generated string content.

## Rules
1. Ensure the prompt forces the LLM to return valid JSON so it can be predictably passed to the `python-docx` handler.
2. In case of LLM parsing error, trigger a deterministic fallback or retry.
