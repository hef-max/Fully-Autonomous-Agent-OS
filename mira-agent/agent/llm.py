"""
LLM Clients - Gemini and Groq
"""
from typing import Dict
from config import settings
from memory import MemoryManager

# LLM imports
try:
    from google import genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("⚠️  google-generativeai not installed")

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    print("⚠️  groq not installed")

# Global clients
groq_client = None
gemini_client = None


def init_llms():
    """Initialize LLM clients"""
    global groq_client, gemini_client
    
    # Gemini for simple chat
    if GEMINI_AVAILABLE and settings.GEMINI_API_KEY:
        try:
            gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
            print("✅ Gemini API connected (chat)")
        except Exception as e:
            print(f"❌ Gemini error: {e}")
    
    # Groq for action/reasoning
    if GROQ_AVAILABLE and settings.GROQ_API_KEY:
        try:
            groq_client = Groq(api_key=settings.GROQ_API_KEY)
            print("✅ Groq API connected (action)")
        except Exception as e:
            print(f"❌ Groq error: {e}")


def gemini_chat(user_input: str, memory: MemoryManager) -> str:
    """Simple conversation with Gemini"""
    
    if not gemini_client:
        return "Gemini tidak tersedia. Pastikan GEMINI_API_KEY sudah di-set."
    
    try:
        # Build context
        context = "Kamu adalah Mira, asisten AI yang ramah. Jawab dengan singkat dan natural.\n\n"
        
        # Add recent history
        recent_convs = memory.get_recent_conversations(limit=5)
        for msg in recent_convs:
            role = "User" if msg["role"] == "user" else "Mira"
            context += f"{role}: {msg['content']}\n"
        
        context += f"User: {user_input}\nMira:"
        
        print("💬 Gemini processing...")
        response = gemini_client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=context
        )
        
        return response.text.strip()
        
    except Exception as e:
        print(f"❌ Gemini error: {e}")
        return f"Maaf, terjadi error: {str(e)}"


def groq_action(user_input: str, memory: MemoryManager) -> Dict:
    """Plan and execute action with Groq"""
    
    if not groq_client:
        return {
            "response": "Groq tidak tersedia. Pastikan GROQ_API_KEY sudah di-set.",
            "action_result": None
        }
    
    # Import here to avoid circular dependency
    from agent.executor import execute_action
    import json
    
    # Plan with Groq
    system_prompt = f"""Kamu adalah Mira, autonomous agent yang bisa melakukan berbagai aksi.

Workspace: {settings.WORKSPACE_PATH}

Available actions:
- file_write: {{"path": "file.txt", "content": "text"}}
- file_read: {{"path": "file.txt"}}
- file_list: {{"path": "."}}
- dir_create: {{"path": "folder"}}
- code_run: {{"code": "print('hello')"}}
- browser_open: {{"url": "https://google.com"}}
- browser_search: {{"query": "search term"}}
- shell_command: {{"command": "ls -la"}}
- mira_look: {{"question_en": "What do you see on screen?"}} 👁️ USE THIS FOR VISION!
- answer_only: {{}} (just answer, no action)

IMPORTANT FOR VISION:
- When user says "lihat", "look", "see", "baca layar", "read screen" → USE mira_look!
- mira_look takes screenshot and analyzes with Moondream AI vision
- question_en must be in ENGLISH (translate if needed)

Examples:
"Lihat layar dan baca judul" → {{"action": "mira_look", "params": {{"question_en": "What is the title on the screen?"}}}}
"Apa yang ada di layar?" → {{"action": "mira_look", "params": {{"question_en": "What do you see on the screen?"}}}}

Context:
{memory.get_context()}

Respond in JSON:
{{
    "action": "action_type",
    "params": {{"param": "value"}},
    "response": "Indonesian response to user"
}}

IMPORTANT: Use ONLY parameter names shown above!"""

    try:
        print("🤖 Groq planning action...")
        
        response = groq_client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            response_format={"type": "json_object"},
            max_tokens=500,
            temperature=0.3
        )
        
        plan = json.loads(response.choices[0].message.content)
        
        action_type = plan.get("action", "answer_only")
        params = plan.get("params", {})
        response_text = plan.get("response", "")
        
        print(f"🎯 Action: {action_type}")
        
        # Execute action
        result = execute_action(action_type, params)
        
        # Update response based on result
        if result and result.get("success"):
            # For mira_look, include the vision answer
            if action_type == "mira_look" and "answer" in result:
                response_text += f"\n\n👁️ {result['answer']}"
            else:
                response_text += f"\n\n✅ {result.get('message', '')}"
        elif result and not result.get("success"):
            response_text += f"\n\n❌ Error: {result.get('error', '')}"
        
        return {
            "response": response_text,
            "action_result": result
        }
        
    except Exception as e:
        print(f"❌ Groq error: {e}")
        return {
            "response": f"Maaf, terjadi error: {str(e)}",
            "action_result": None
        }
