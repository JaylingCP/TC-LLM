import requests
import json
import os
import sys

BASE_URL = "http://localhost:8000"
FILE_PATH = "requirements_viz.pdf"

def test_upload_and_analyze():
    print(f"Testing with file: {FILE_PATH}")
    if not os.path.exists(FILE_PATH):
        print("Error: File not found.")
        sys.exit(1)

    # 1. Upload
    print("1. Testing Upload API...")
    try:
        with open(FILE_PATH, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{BASE_URL}/api/upload", files=files)
            
        if response.status_code == 200:
            data = response.json()
            filename = data.get('filename')
            print(f"   Success! Filename: {filename}")
        else:
            print(f"   Failed: {response.status_code} - {response.text}")
            sys.exit(1)
            
    except Exception as e:
        print(f"   Exception during upload: {e}")
        sys.exit(1)

    # 2. Analyze (Streaming)
    print("2. Testing Analyze API (Streaming)...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/analyze", 
            json={"filename": filename},
            stream=True
        )
        
        if response.status_code != 200:
            print(f"   Failed to start analysis: {response.status_code} - {response.text}")
            sys.exit(1)
            
        print("   Stream started. Receiving events...")
        
        full_result = False
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8')
                try:
                    event = json.loads(decoded_line)
                    status = event.get('status')
                    progress = event.get('progress')
                    print(f"   -> Status: {status}, Progress: {progress}%")
                    
                    if status == "complete" and "result" in event:
                        full_result = True
                        result = event['result']
                        print(f"   Analysis Complete. Found {len(result)} test cases.")
                        
                        # Basic Validation
                        if len(result) > 0:
                            first_tc = result[0]
                            print(f"   Sample TC ID: {first_tc.get('id')}")
                            print(f"   Sample TC Title: {first_tc.get('title')}")
                            if 'bounding_box' in str(first_tc.get('steps')):
                                print("   [Pass] Bounding boxes detected in steps.")
                            if first_tc.get('image_ref'):
                                print(f"   [Pass] Image reference found: {first_tc.get('image_ref')}")
                        else:
                            print("   [Warning] No test cases returned.")
                            
                except json.JSONDecodeError:
                    print(f"   Stream error (not json): {decoded_line}")

        if full_result:
            print("\nTest PASSED ✅")
        else:
            print("\nTest FAILED ❌ (Did not receive complete status)")
            
    except Exception as e:
        print(f"   Exception during analysis: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_upload_and_analyze()
