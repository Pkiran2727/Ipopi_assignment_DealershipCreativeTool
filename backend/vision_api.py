import os
import json
import time
import threading
from gradio_client import Client, handle_file

def print_with_time(msg):
    from datetime import datetime
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def extract_json_block(text):
    if "```json" in text:
        start = text.find("```json") + 7
        end = text.rfind("```")
        return text[start:end].strip()
    elif "```" in text:
        start = text.find("```") + 3
        end = text.rfind("```")
        return text[start:end].strip()
    if text.strip().startswith("{") and text.strip().endswith("}"):
        return text.strip()
    return None

def analyze_image_with_vision_model(image_path):
    """
    Calls the Qwen-VL model via gradio_client to analyze the background image.
    Returns JSON with recommended panel_alignment ('bottom', 'top', 'center') 
    and logo_preference ('light', 'dark').
    """
    model_key = "qwen_3_vl_30b"
    prompt = '''
    Analyze this background image intended for a dealership creative.
    Determine:
    1. The best vertical alignment for a text panel so it doesn't obstruct the main subject (e.g. the car). Options: 'top', 'bottom'.
    2. Whether a light logo or dark logo would look best placed in the open space based on background brightness. Options: 'light', 'dark'.
    
    Output strictly as JSON:
    {
      "panel_alignment": "bottom",
      "logo_preference": "light"
    }
    '''
    max_retries = 3
    attempt = 1
    
    while attempt <= max_retries:
        try:
            print_with_time(f"Calling Vision Model (Attempt {attempt})...")
            
            client = Client("Qwen/Qwen3-VL-30B-A3B-Demo")
            client.predict(api_name="/clear_conversation_history")
            
            file_arg = [handle_file(image_path)]
            
            result = client.predict(
                input_value={"files": file_arg, "text": prompt},
                api_name="/add_message"
            )
            
            response_text = result[1]['value'][1]['content'][0]['content']
            
            json_str = extract_json_block(response_text)
            if json_str:
                data = json.loads(json_str)
                # Validating output
                if "panel_alignment" in data and "logo_preference" in data:
                    print_with_time("Vision Analysis Successful!")
                    return data
                    
        except Exception as e:
            print_with_time(f"Vision API Attempt {attempt} failed: {e}")
            
        attempt += 1
        time.sleep(2)
        
    print_with_time("Falling back to default visual settings.")
    return {
        "panel_alignment": "bottom",
        "logo_preference": "light"  # Safest default
    }
