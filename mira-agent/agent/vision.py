"""
Vision Module - Moondream API Integration
"""
from typing import Dict
import base64
import io
import pyautogui
import requests
from config import settings


def mira_look(question_en: str) -> Dict:
    """Mira takes screenshot and analyzes with Moondream"""
    try:
        # Take screenshot
        print(f"📸 Taking screenshot...")
        screenshot = pyautogui.screenshot()
        img_byte_arr = io.BytesIO()
        screenshot.save(img_byte_arr, format='PNG')
        base64_image = base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')

        # Check if API key available
        if not settings.MOONDREAM_API_KEY:
            return {
                "success": False,
                "error": "MOONDREAM_API_KEY not set. Set with: export MOONDREAM_API_KEY='your-key'"
            }
        
        print(f"👁️ Mira sedang menganalisis tampilan visual dengan Moondream API...")
        
        # Call Moondream API
        response = requests.post(
            "https://api.moondream.ai/v1/query",
            headers={
                "X-Moondream-Auth": settings.MOONDREAM_API_KEY,
                "Content-Type": "application/json"
            },
            json={
                "image": base64_image,
                "question": question_en,
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get("answer", "No answer returned")
            print(f"✅ Moondream response: {answer[:100]}...")
            return {
                "success": True,
                "answer": answer,
                "message": f"Mira melihat: {answer[:50]}..."
            }
        else:
            error_msg = f"Moondream API error {response.status_code}: {response.text[:200]}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg
            }
            
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Moondream API timeout (>30s)"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": f"Network error - {str(e)}"}
    except Exception as e:
        return {"success": False, "error": str(e)}
