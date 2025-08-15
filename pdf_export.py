from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors

def export_resume_to_pdf(file_path, resume_data, template_style="Professional"):
    c = canvas.Canvas(file_path, pagesize=letter)
    width, height = letter

    name = resume_data.get("name", "")
    email = resume_data.get("email", "")
    phone = resume_data.get("phone", "")
    summary = resume_data.get("summary", "")
    experience = resume_data.get("experience", [])
    education = resume_data.get("education", [])
    skills = resume_data.get("skills", [])

    # Pick style colors
    if template_style == "Professional":
        title_color = colors.HexColor("#003366")
        text_color = colors.black
    elif template_style == "Minimalist":
        title_color = colors.black
        text_color = colors.gray
    elif template_style == "Creative":
        title_color = colors.HexColor("#FF5733")
        text_color = colors.HexColor("#333333")
    else:
        title_color = colors.black
        text_color = colors.black

    # Draw Name
    c.setFillColor(title_color)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, name)

    # Contact Info
    c.setFont("Helvetica", 10)
    c.setFillColor(text_color)
    c.drawString(50, height - 70, f"Email: {email} | Phone: {phone}")

    # Summary
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(title_color)
    c.drawString(50, height - 100, "Summary")
    c.setFont("Helvetica", 10)
    c.setFillColor(text_color)
    c.drawString(50, height - 115, summary)

    # Experience
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(title_color)
    c.drawString(50, height - 145, "Experience")
    y = height - 160
    for exp in experience:
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(text_color)
        c.drawString(50, y, exp.get("title", ""))
        y -= 12
        c.setFont("Helvetica", 10)
        c.drawString(50, y, exp.get("description", ""))
        y -= 20

    # Education
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(title_color)
    c.drawString(50, y - 10, "Education")
    y -= 25
    for edu in education:
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(text_color)
        c.drawString(50, y, edu.get("degree", ""))
        y -= 12
        c.setFont("Helvetica", 10)
        c.drawString(50, y, edu.get("institution", ""))
        y -= 20

    # Skills
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(title_color)
    c.drawString(50, y - 10, "Skills")
    y -= 25
    c.setFont("Helvetica", 10)
    c.setFillColor(text_color)
    c.drawString(50, y, ", ".join(skills))

    c.showPage()
    c.save()
