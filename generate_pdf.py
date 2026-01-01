import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate_pdf(source_md, output_pdf):
    c = canvas.Canvas(output_pdf, pagesize=letter)
    width, height = letter
    y = height - 40
    
    # Try to register a font that supports Chinese
    font_name = "Helvetica" # Default fallback
    
    # Common Windows fonts for Chinese
    possible_fonts = [
        ("Microsoft YaHei", "C:\\Windows\\Fonts\\msyh.ttc"),
        ("SimHei", "C:\\Windows\\Fonts\\simhei.ttf"),
        ("SimSun", "C:\\Windows\\Fonts\\simsun.ttc"),
    ]
    
    selected_font = None
    
    for name, path in possible_fonts:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                selected_font = name
                break
            except Exception as e:
                print(f"Could not load font {name}: {e}")
    
    if selected_font:
        font_name = selected_font
        print(f"Using font: {font_name}")
    else:
        print("Warning: No Chinese font found. Output may not render correctly.")
        
    c.setFont(font_name, 12)
    
    if os.path.exists(source_md):
        with open(source_md, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        for line in lines:
            line = line.strip()
            
            # Simple content rendering
            c.drawString(40, y, line)
            y -= 15
            
            # Embed Login Mockup
            if "2.0 用户登录" in line or "登录界面" in line:
                 y -= 10
                 try:
                     c.drawImage("login_cn.png", 60, y - 220, width=440, height=220, preserveAspectRatio=True)
                     y -= 230
                 except Exception as e:
                     print(f"Could not load login_cn.png: {e}")

            # Embed Import Mockup after "2.1 数据导入" section
            if "2.1 数据导入" in line:
                 y -= 10
                 if y < 250:
                     c.showPage()
                     y = height - 40
                     c.setFont(font_name, 12)
                 try:
                     c.drawImage("import_cn.png", 60, y - 220, width=440, height=220, preserveAspectRatio=True)
                     y -= 230
                 except Exception as e:
                     print(f"Could not load import_cn.png: {e}")

            # Embed Dashboard Mockup after "2.3 仪表盘" section
            if "2.3 仪表盘" in line:
                 y -= 10
                 if y < 250: # Check if enough space
                     c.showPage()
                     y = height - 40
                     c.setFont(font_name, 12)
                     
                 try:
                     c.drawImage("dashboard_cn.png", 60, y - 250, width=450, height=250, preserveAspectRatio=True)
                     y -= 260
                 except Exception as e:
                     print(f"Could not load dashboard_cn.png: {e}")

            if y < 40:
                c.showPage()
                y = height - 40
                c.setFont(font_name, 12)
    else:
        c.drawString(40, y, "Source file not found.")

    c.save()
    print(f"Generated {output_pdf}")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    md_path = os.path.join(current_dir, "requirements_viz.md")
    pdf_path = os.path.join(current_dir, "requirements_viz.pdf")
    generate_pdf(md_path, pdf_path)
