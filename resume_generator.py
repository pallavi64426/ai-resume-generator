import json
from typing import Dict, Any, List, Optional

def _build_prompt(user_data: Dict[str, Any], want_linkedin: bool, want_cover: bool) -> str:
    return f"""
You are an expert resume writer and ATS optimization assistant.

Create an ATS-friendly resume from the following raw data.
Return STRICT JSON (no backticks), with the exact schema:
{{
  "header": {{
    "name": "", "email": "", "phone": "", "location": "", "links": []
  }},
  "summary": "",
  "skills": [],
  "experience": [{{"company": "", "role": "", "dates": "", "bullets": []}}],
  "projects": [{{"name": "", "tech": "", "bullets": []}}],
  "education": [{{"degree": "", "school": "", "dates": "", "highlights": []}}],
  "achievements": [],
  "linkedin_summary": "",
  "cover_letter": ""
}}

Guidelines:
- Use rich, action-oriented bullet points with measurable impact where possible.
- Keep bullets concise (max ~18 words).
- Skills as a clean, deduplicated list.
- Convert raw 'experience_raw' and 'projects_raw' lines into structured entries.
- If some sections are missing, gracefully omit them but keep valid JSON.
- Keep tone professional, suited for the target role.

User data (JSON-like):
{json.dumps(user_data, ensure_ascii=False, indent=2)}
LinkedIn summary required: {str(want_linkedin)}
Cover letter required: {str(want_cover)}
"""

def _call_openai(prompt: str, api_key: str, model: str) -> str:
    # Uses OpenAI's Python SDK (v1.x)
    from openai import OpenAI
    client = OpenAI(api_key=api_key)

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant that outputs only valid JSON when asked to."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        response_format={"type": "json_object"}
    )
    return resp.choices[0].message.content

def generate_resume_sections(
    user_data: Dict[str, Any],
    api_key: str,
    model: str = "gpt-4o-mini",
    want_linkedin: bool = True,
    want_cover: bool = True,
) -> Dict[str, Any]:
    prompt = _build_prompt(user_data, want_linkedin, want_cover)
    raw = _call_openai(prompt, api_key, model)

    try:
        data = json.loads(raw)
    except Exception:
        # Attempt to repair JSON if needed
        import re
        raw_fixed = re.sub(r"```json|```", "", raw).strip()
        data = json.loads(raw_fixed)

    # Ensure minimum keys
    data.setdefault("header", {})
    hdr = data["header"]
    hdr.setdefault("name", user_data.get("name", ""))
    hdr.setdefault("email", user_data.get("email", ""))
    hdr.setdefault("phone", user_data.get("phone", ""))
    hdr.setdefault("location", user_data.get("location", ""))
    hdr.setdefault("links", user_data.get("links", []))

    data.setdefault("skills", user_data.get("skills", []))
    data.setdefault("experience", [])
    data.setdefault("projects", [])
    data.setdefault("education", [])
    data.setdefault("achievements", [])
    if not want_linkedin:
        data["linkedin_summary"] = ""
    if not want_cover:
        data["cover_letter"] = ""

    return data
