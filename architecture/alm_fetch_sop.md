# ALM Fetching SOP

**Goal:** Retrieve the JSON representation of a user story given its ticket ID.
**Input:** `domain`, `email`, `api_token`, `ticket_id`
**Output:** JSON string containing the title and description of the ticket.

## Rules
1. Only return the necessary fields (`summary` and `description`). Do not bloat the LLM with unnecessary JSON metadata.
2. If ticket doesn't exist, return a clear deterministic error.
