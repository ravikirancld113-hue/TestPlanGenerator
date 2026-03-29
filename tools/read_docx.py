import sys
import json
import os
from docx import Document

def read_docx_content(file_path):
    if not os.path.exists(file_path):
        return {"status": "error", "message": f"File not found at {file_path}"}
    
    try:
        doc = Document(file_path)
        sections = []
        
        # Extract text while preserving basic heading structure
        for p in doc.paragraphs:
            text = p.text.strip()
            if not text: continue
            
            style = p.style.name.lower()
            sections.append({
                "text": text,
                "is_heading": "heading" in style,
                "style": style
            })
            
        return {"status": "success", "data": sections}
    except Exception as e:
        return {"status": "error", "message": f"Read failed: {str(e)}"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)
        
    path = sys.argv[1]
    print(json.dumps(read_docx_content(path)))
