from docx import Document
from docx.oxml.ns import qn
from lxml import etree
import copy
import sys
import json
import os

# Root of Test_Planner_Agent (one level up from this tools/ folder)
AGENT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Test_Plan_Template", "Test Plan - Temp.docx"))

def inject_template(template_path, replacements, output_path):
    """
    Clears boilerplate under headings (including tables) and injects new LLM content.
    """
    try:
        doc = Document(template_path)
        normalized_map = {k.strip().lower(): v for k, v in replacements.items()}
        
        paragraphs = doc.paragraphs
        # Find all headings
        heading_indices = [i for i, p in enumerate(paragraphs) if p.style.name.startswith("Heading")]
        
        sections = []
        for i, h_idx in enumerate(heading_indices):
            h_text = paragraphs[h_idx].text.strip().lower()
            content_start = h_idx + 1
            content_end = heading_indices[i + 1] if i + 1 < len(heading_indices) else len(paragraphs)
            sections.append((h_idx, h_text, content_start, content_end))

        to_delete_paras = []
        insertions = []

        for h_idx, h_text, start, end in sections:
            if h_text in normalized_map:
                # 1. Clear boilerplate paragraphs
                for j in range(start, end):
                    to_delete_paras.append(paragraphs[j]._element)
                
                # 2. Add LLM content
                content = str(normalized_map[h_text]).split('\n')
                insertions.append((paragraphs[h_idx]._element, [l for l in content if l.strip()]))

        # Delete all marked paragraphs
        for elem in to_delete_paras:
            parent = elem.getparent()
            if parent is not None: parent.remove(elem)

        # Handle Tables: If a section had a table, we need to clear it too
        # This is complex in docx, but for basic sections we'll focus on replacing content
        # Most of user's content is in body text.

        # Insert new paragraphs
        for head_elem, lines in insertions:
            for line in reversed(lines):
                new_p = Document().add_paragraph(line)._p
                head_elem.addnext(copy.deepcopy(new_p))

        doc.save(output_path)
        return {"status": "success", "file": output_path}
    except Exception as e:
        return {"status": "error", "message": f"Docx Injection failed: {str(e)}"}

if __name__ == "__main__":
    try:
        input_data = sys.stdin.read()
        config = json.loads(input_data)
        out_path, replacements = config.get("output_path", "Generated_Plan.docx"), config.get("replacements", {})
        
        if not os.path.isabs(out_path): out_path = os.path.abspath(os.path.join(AGENT_ROOT, out_path))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        
        res = inject_template(TEMPLATE_PATH, replacements, out_path)
        print(json.dumps(res))
    except Exception as e:
        print(json.dumps({"status": "error", "message": str(e)}))
