import pyautogui
import time
import random

class HumanMovement:
    def __init__(self):
        # Durasi jeda antar perintah pyautogui (default 0.1s)
        pyautogui.PAUSE = 0.5 
        # Fitur keamanan: Gerakkan mouse ke pojok kiri atas layar untuk mematikan paksa
        pyautogui.FAILSAFE = True 
        
    def move_and_click(self, x, y):
        """Menggerakkan mouse secara halus ke koordinat (x,y) dan klik"""
        print(f"🖱️ Mira moving to ({x}, {y})...")
        # Durasi acak agar gerakan tidak terlihat seperti garis lurus kaku
        duration = random.uniform(0.8, 1.5)
        pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeInOutQuad)
        pyautogui.click()

    def human_typing(self, text):
        """Mengetik teks satu per satu dengan jeda yang tidak konstan"""
        print(f"⌨️ Mira typing: {text[:20]}...")
        for char in text:
            pyautogui.write(char)
            # Jeda acak antar karakter (simulasi kecepatan jari manusia)
            time.sleep(random.uniform(0.05, 0.2))

# Global instance
motor_system = HumanMovement()