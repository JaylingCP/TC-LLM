import os
import pypdf
import docx

def parse_document(file_path: str) -> dict:
    """
    Extract text content from a file based on its extension.
    Supported formats: .pdf, .docx, .md, .txt
    """
    # 1. Check extension
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    try:
        if ext == '.pdf':
            return _parse_pdf(file_path)
        elif ext == '.docx':
            return _parse_docx(file_path)
        elif ext in ['.md', '.txt']:
            return _parse_text(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    except Exception as e:
        raise Exception(f"Failed to parse document: {str(e)}")

def _parse_pdf(path: str) -> dict:
    text = ""
    images = []
    
    # Ensure static images dir exists
    image_dir = "backend/app/static/extracted_images"
    os.makedirs(image_dir, exist_ok=True)
    
    with open(path, 'rb') as f:
        reader = pypdf.PdfReader(f)
        for page_num, page in enumerate(reader.pages):
            text += page.extract_text() + "\n"
            
            # Extract images
            for image_file_object in page.images:
                try:
                    # Save image
                    image_name = f"{os.path.basename(path)}_{page_num}_{image_file_object.name}"
                    image_path = os.path.join(image_dir, image_name)
                    
                    with open(image_path, "wb") as img_f:
                        img_f.write(image_file_object.data)
                        
                    # Add URL (relative for frontend)
                    images.append(f"/static/extracted_images/{image_name}")
                except Exception as e:
                    print(f"Failed to extract image: {e}")
                    
    return {"text": text, "images": images}

def _parse_docx(path: str) -> dict:
    doc = docx.Document(path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return {"text": text, "images": []} # TODO: Support DOCX images later

def _parse_text(path: str) -> dict:
    with open(path, 'r', encoding='utf-8') as f:
        return {"text": f.read(), "images": []}
