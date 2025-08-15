#!/usr/bin/env python3
"""
AI Resume Generator - Desktop App (Tkinter)
Author: ChatGPT
Description:
  - Collects user details
  - Uses OpenAI API to generate ATS-friendly resume sections
  - Exports a polished PDF with ReportLab
  - Optional: generates LinkedIn summary and cover letter
"""

import os
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, Any, Optional

# OpenAI SDK (pip install openai)
try:
    from openai import OpenAI
except Exception:
    OpenAI = None

from pdf_export import export_resume_to_pdf
from resume_generator import generate_resume_sections

APP_TITLE = "AI Resume Generator"
DEFAULT_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

class ResumeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("980x720")
        self.minsize(900, 650)

        self._build_style()
        self._build_widgets()

    def _build_style(self):
        style = ttk.Style(self)
        try:
            self.tk.call("source", "sun-valley.tcl")
            style.theme_use("sun-valley-dark")
        except Exception:
            # Fallback to default style if custom theme missing
            style.theme_use("clam")

        style.configure("TFrame", padding=10)
        style.configure("TLabel", padding=(2, 2))
        style.configure("Heading.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("TButton", padding=(10, 6))
        style.configure("TNotebook.Tab", padding=(12, 6))

    def _build_widgets(self):
        container = ttk.Notebook(self)
        container.pack(fill="both", expand=True)

        self.frame_inputs = ttk.Frame(container)
        self.frame_preview = ttk.Frame(container)
        self.frame_settings = ttk.Frame(container)

        container.add(self.frame_inputs, text="Input")
        container.add(self.frame_preview, text="Preview")
        container.add(self.frame_settings, text="Settings")

        # ---------------- Inputs ----------------
        grid = self.frame_inputs
        row = 0

        ttk.Label(grid, text="Personal Details", style="Heading.TLabel").grid(row=row, column=0, sticky="w", pady=(0,6))
        row += 1

        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.location_var = tk.StringVar()
        self.role_var = tk.StringVar()

        self.links_text = tk.Text(grid, height=3, width=60)
        self.skills_text = tk.Text(grid, height=4, width=60)
        self.experience_text = tk.Text(grid, height=8, width=60)
        self.projects_text = tk.Text(grid, height=6, width=60)
        self.education_text = tk.Text(grid, height=4, width=60)
        self.extras_text = tk.Text(grid, height=4, width=60)

        ttk.Label(grid, text="Full Name").grid(row=row, column=0, sticky="w")
        ttk.Entry(grid, textvariable=self.name_var, width=45).grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Email").grid(row=row, column=0, sticky="w")
        ttk.Entry(grid, textvariable=self.email_var, width=45).grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Phone").grid(row=row, column=0, sticky="w")
        ttk.Entry(grid, textvariable=self.phone_var, width=45).grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Location (City, Country)").grid(row=row, column=0, sticky="w")
        ttk.Entry(grid, textvariable=self.location_var, width=45).grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Target Role (e.g., 'AI/ML Intern')").grid(row=row, column=0, sticky="w")
        ttk.Entry(grid, textvariable=self.role_var, width=45).grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Portfolio/Links (comma-separated)").grid(row=row, column=0, sticky="nw")
        self.links_text.grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Skills (comma-separated)").grid(row=row, column=0, sticky="nw")
        self.skills_text.grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Experience (one per line: Company | Role | Dates | Bullets)").grid(row=row, column=0, sticky="nw")
        self.experience_text.grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Projects (one per line: Name | Tech | What you built | Impact)").grid(row=row, column=0, sticky="nw")
        self.projects_text.grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Education (one per line: Degree | School | Dates | Highlights)").grid(row=row, column=0, sticky="nw")
        self.education_text.grid(row=row, column=1, sticky="w")
        row += 1

        ttk.Label(grid, text="Achievements/Certifications (optional)").grid(row=row, column=0, sticky="nw")
        self.extras_text.grid(row=row, column=1, sticky="w")
        row += 1

        btns = ttk.Frame(grid)
        btns.grid(row=row, column=1, sticky="e", pady=8)
        ttk.Button(btns, text="Generate with AI", command=self.on_generate).grid(row=0, column=0, padx=6)
        ttk.Button(btns, text="Clear", command=self.on_clear).grid(row=0, column=1, padx=6)
        ttk.Button(btns, text="Load JSON", command=self.on_load_json).grid(row=0, column=2, padx=6)
        ttk.Button(btns, text="Save JSON", command=self.on_save_json).grid(row=0, column=3, padx=6)

        # ---------------- Preview ----------------
        self.preview_text = tk.Text(self.frame_preview, wrap="word")
        self.preview_text.pack(fill="both", expand=True, padx=10, pady=10)

        bottom_bar = ttk.Frame(self.frame_preview)
        bottom_bar.pack(fill="x", padx=10, pady=(0,10))

        self.style_var = tk.StringVar(value="Professional")
        ttk.Label(bottom_bar, text="Style:").pack(side="left")
        ttk.Combobox(bottom_bar, textvariable=self.style_var, values=["Professional", "Minimalist", "Creative"], width=18, state="readonly").pack(side="left", padx=6)

        ttk.Button(bottom_bar, text="Export PDF", command=self.on_export_pdf).pack(side="right")

        # ---------------- Settings ----------------
        s = self.frame_settings

        self.api_key_var = tk.StringVar(value=os.environ.get("OPENAI_API_KEY", ""))
        self.model_var = tk.StringVar(value=DEFAULT_MODEL)

        ttk.Label(s, text="OpenAI API Key", style="Heading.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Entry(s, textvariable=self.api_key_var, width=60, show="*").grid(row=0, column=1, sticky="w", pady=(0,10))

        ttk.Label(s, text="Model (e.g., gpt-4o-mini, gpt-4o)",).grid(row=1, column=0, sticky="w")
        ttk.Entry(s, textvariable=self.model_var, width=40).grid(row=1, column=1, sticky="w")

        self.include_linkedin_var = tk.BooleanVar(value=True)
        self.include_cover_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(s, text="Generate LinkedIn Summary", variable=self.include_linkedin_var).grid(row=2, column=0, sticky="w", pady=(10,0))
        ttk.Checkbutton(s, text="Generate Cover Letter", variable=self.include_cover_var).grid(row=2, column=1, sticky="w", pady=(10,0))

        ttk.Label(s, text="Notes:", style="Heading.TLabel").grid(row=3, column=0, sticky="w", pady=(20,0))
        notes = (
            "• Your API key is only used locally on your machine.\n"
            "• Keep your key safe. Consider setting it as an environment variable OPENAI_API_KEY.\n"
            "• Export quality depends on input detail—add measurable impact where possible."
        )
        ttk.Label(s, text=notes, justify="left").grid(row=4, column=0, columnspan=2, sticky="w")

    # ------------- Helpers -------------
    def _collect_data(self) -> Dict[str, Any]:
        data = {
            "name": self.name_var.get().strip(),
            "email": self.email_var.get().strip(),
            "phone": self.phone_var.get().strip(),
            "location": self.location_var.get().strip(),
            "target_role": self.role_var.get().strip(),
            "links": [s.strip() for s in self.links_text.get("1.0", "end").strip().split(",") if s.strip()],
            "skills": [s.strip() for s in self.skills_text.get("1.0", "end").strip().split(",") if s.strip()],
            "experience_raw": self.experience_text.get("1.0", "end").strip(),
            "projects_raw": self.projects_text.get("1.0", "end").strip(),
            "education_raw": self.education_text.get("1.0", "end").strip(),
            "extras_raw": self.extras_text.get("1.0", "end").strip(),
        }
        return data

    def _render_preview(self, sections: Dict[str, Any]) -> str:
        # Convert structured sections to a human-readable preview
        lines = []
        hdr = sections.get("header", {})
        lines.append(f"{hdr.get('name','').upper()}")
        contact = " | ".join([v for v in [hdr.get("email"), hdr.get("phone"), hdr.get("location")] if v])
        links = hdr.get("links", [])
        if links:
            contact += (" | " if contact else "") + " • ".join(links)
        if contact:
            lines.append(contact)
        lines.append("")
        if sections.get("summary"):
            lines.append("SUMMARY")
            lines.append(sections["summary"])
            lines.append("")
        if sections.get("skills"):
            lines.append("SKILLS")
            lines.append(", ".join(sections["skills"]))
            lines.append("")
        if sections.get("experience"):
            lines.append("EXPERIENCE")
            for exp in sections["experience"]:
                title = f"{exp.get('role','')} — {exp.get('company','')} ({exp.get('dates','')})"
                lines.append(title)
                for b in exp.get("bullets", []):
                    lines.append(f"  • {b}")
                lines.append("")
        if sections.get("projects"):
            lines.append("PROJECTS")
            for pr in sections["projects"]:
                title = f"{pr.get('name','')} — {pr.get('tech','')}"
                lines.append(title)
                for b in pr.get("bullets", []):
                    lines.append(f"  • {b}")
                lines.append("")
        if sections.get("education"):
            lines.append("EDUCATION")
            for ed in sections["education"]:
                title = f"{ed.get('degree','')} — {ed.get('school','')} ({ed.get('dates','')})"
                lines.append(title)
                if ed.get("highlights"):
                    for h in ed["highlights"]:
                        lines.append(f"  • {h}")
                lines.append("")
        if sections.get("achievements"):
            lines.append("ACHIEVEMENTS / CERTIFICATIONS")
            for a in sections["achievements"]:
                lines.append(f"  • {a}")
            lines.append("")

        if sections.get("linkedin_summary"):
            lines.append("LINKEDIN SUMMARY")
            lines.append(sections["linkedin_summary"])
            lines.append("")

        if sections.get("cover_letter"):
            lines.append("COVER LETTER")
            lines.append(sections["cover_letter"])
            lines.append("")
        return "\n".join(lines)

    # ------------- Callbacks -------------
    def on_generate(self):
        data = self._collect_data()

        api_key = self.api_key_var.get().strip() or os.environ.get("OPENAI_API_KEY", "")
        if not api_key:
            messagebox.showerror("Missing API key", "Please provide your OpenAI API key in Settings.")
            return

        model = self.model_var.get().strip() or DEFAULT_MODEL

        try:
            sections = generate_resume_sections(
                user_data=data,
                api_key=api_key,
                model=model,
                want_linkedin=self.include_linkedin_var.get(),
                want_cover=self.include_cover_var.get()
            )
            self.generated_sections = sections
            preview = self._render_preview(sections)
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", preview)
            messagebox.showinfo("Success", "AI content generated. Check the Preview tab.")
        except Exception as e:
            messagebox.showerror("Generation Failed", str(e))

    def on_clear(self):
        for var in [self.name_var, self.email_var, self.phone_var, self.location_var, self.role_var]:
            var.set("")
        for t in [self.links_text, self.skills_text, self.experience_text, self.projects_text, self.education_text, self.extras_text]:
            t.delete("1.0", "end")
        if hasattr(self, "generated_sections"):
            del self.generated_sections
        self.preview_text.delete("1.0", "end")

    def on_load_json(self):
        path = filedialog.askopenfilename(
            title="Load JSON",
            filetypes=[("JSON files", "*.json")]
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Populate fields
            self.name_var.set(data.get("name", ""))
            self.email_var.set(data.get("email", ""))
            self.phone_var.set(data.get("phone", ""))
            self.location_var.set(data.get("location", ""))
            self.role_var.set(data.get("target_role", ""))

            self.links_text.delete("1.0", "end")
            self.links_text.insert("1.0", ", ".join(data.get("links", [])))

            self.skills_text.delete("1.0", "end")
            self.skills_text.insert("1.0", ", ".join(data.get("skills", [])))

            self.experience_text.delete("1.0", "end")
            self.experience_text.insert("1.0", data.get("experience_raw", ""))

            self.projects_text.delete("1.0", "end")
            self.projects_text.insert("1.0", data.get("projects_raw", ""))

            self.education_text.delete("1.0", "end")
            self.education_text.insert("1.0", data.get("education_raw", ""))

            self.extras_text.delete("1.0", "end")
            self.extras_text.insert("1.0", data.get("extras_raw", ""))

            messagebox.showinfo("Loaded", "Data loaded from JSON.")
        except Exception as e:
            messagebox.showerror("Load Failed", str(e))

    def on_save_json(self):
        data = self._collect_data()
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Saved", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("Save Failed", str(e))

    def on_export_pdf(self):
        if not hasattr(self, "generated_sections"):
            messagebox.showerror("No Content", "Generate AI content first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        if not path:
            return
        try:
            export_resume_to_pdf(self.generated_sections, path, style=self.style_var.get())
            messagebox.showinfo("Exported", f"PDF saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Failed", str(e))


if __name__ == "__main__":
    app = ResumeApp()
    app.mainloop()
