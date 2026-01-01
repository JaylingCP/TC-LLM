from html2image import Html2Image
import os

def capture_screens():
    hti = Html2Image(output_path='.')

    # Define files to capture
    mockups = [
        ('mockups/login.html', 'login_cn.png'),
        ('mockups/import.html', 'import_cn.png'),
        ('mockups/dashboard.html', 'dashboard_cn.png')
    ]

    for html_rel_path, output_filename in mockups:
        html_abs_path = os.path.abspath(html_rel_path)
        print(f"Capturing {html_abs_path} -> {output_filename}")
        
        # html2image works best with URLs, for local files use file://
        url = f"file:///{html_abs_path.replace(os.sep, '/')}"
        
        try:
            hti.screenshot(url=url, save_as=output_filename, size=(1200, 800))
            print(f"Success: {output_filename}")
        except Exception as e:
            print(f"Failed to capture {output_filename}: {e}")

if __name__ == "__main__":
    capture_screens()
