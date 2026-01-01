import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Initialize OpenAI Client
# Note: User must set OPENAI_API_KEY in .env
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL") # Optional: Support for other providers
)

async def generate_test_cases(content_data: dict):
    """
    Analyze requirements and generate structured test cases using LLM.
    Supports multimodal input (text + images).
    """
    requirement_text = content_data.get("text", "")
    images = content_data.get("images", [])
    
    system_prompt = """You are an expert QA Engineer. 
    Your task is to analyze software requirement documents (text and screenshots) and generate detailed test cases.
    
    Output Format:
    Return a strictly valid JSON object with a single key 'test_cases', which is a list of objects.
    Each object must have:
    - id: string (e.g., TC001)
    - title: string
    - pre_condition: string
    - steps: list of objects (each has "instruction": string, "bounding_box": [xmin, ymin, xmax, ymax] optional 0-1000 scale 2D coordinates)
    - expected_result: string
    - image_ref: string (optional). The filename of the screenshot that shows the PRE-CONDITION or is the context for the STEPS.
    - expected_result_image_ref: string (optional). The filename of the screenshot that shows the EXPECTED RESULT state. 
      (Example: If testing "Login", 'image_ref' should be 'login_cn.png', and 'expected_result_image_ref' can be 'dashboard_cn.png' if the result is entering the dashboard).
      You have access to multiple images. Choose the most appropriate one for each field.
    """
    
    # Construct User Message with Text and Images
    user_content = [
        {"type": "text", "text": f"Please analyze the following requirement text and screenshots. Generate comprehensive test cases covering positive and negative scenarios.\n\nRequirement Text:\n{requirement_text[:15000]}"}
    ]
    
    # Add images to the message
    import base64
    
    for img_url in images[:5]: # Limit increased to 5
        try:
            # Convert local relative path to absolute file path
            # img_url is like "/static/extracted_images/..."
            local_path = os.path.join(os.getcwd(), "backend", "app", img_url.lstrip("/"))
            filename = os.path.basename(img_url)
            
            with open(local_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            # Contextualize the image
            user_content.append({
                "type": "text",
                "text": f"Image Reference: {filename}"
            })
                
            user_content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}"
                }
            })
        except Exception as e:
            print(f"Error encoding image {img_url}: {e}")
    
    try:
        response = client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "qwen-vl-plus"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        
        # Clean up markdown code blocks if present (some models return ```json ... ```)
        if content.startswith("```"):
            content = content.strip("`").replace("json\n", "").replace("json", "")
            
        data = json.loads(content)
        
        # Inject image references back to test cases if possible (simple heuristic)
        # Or just return what the AI generated including image_ref
        return data.get("test_cases", [])
        
    except Exception as e:
        print(f"AI Generation Error: {e}")
        return [
            {
                "id": "ERR001", 
                "title": "Error Generating Test Cases", 
                "pre_condition": "Valid API Key in .env", 
                "steps": ["Check console logs", "Verify OpenAI API Key", "Check Model Support"], 
                "expected_result": f"Error: {str(e)}"
            }
        ]
