# DOCX Template Handling SOP

**Goal:** Read `Test_Plan_Template.docx`, read the placeholders from the LLM, and build the output document file.
**Input:** `template_path`, `generated_markdown` or string
**Output:** Path to the newly saved `.docx` in the `.tmp/` directory.

## Rules
1. Never overwrite the original template.
2. Maintain all styling. Replace the targeted keywords deterministically using `python-docx`.
