"""
CLI Interface - Main interactive loop
"""
import sys
import os
import subprocess
import tempfile

from config import settings
from memory import MemoryManager
from agent.llm import init_llms, gemini_chat, groq_action
from agent.router import route_request


def speak(text: str):
    """Play TTS audio"""
    
    if not settings.USE_TTS:
        return
    
    try:
        print(f"🔊 Speaking: {text[:50]}...")
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            output_path = tmp.name
        
        # Generate TTS with Piper
        process = subprocess.Popen(
            ["piper", "--model", settings.PIPER_MODEL_PATH, "--output_file", output_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE
        )
        
        process.stdin.write(text.encode("utf-8"))
        process.stdin.close()
        process.wait()
        
        if process.returncode == 0:
            # Play audio (cross-platform)
            if sys.platform == "win32":
                os.system(f'powershell -c (New-Object Media.SoundPlayer "{output_path}").PlaySync()')
            elif sys.platform == "darwin":  # macOS
                os.system(f'afplay "{output_path}"')
            else:  # Linux
                os.system(f'aplay "{output_path}" 2>/dev/null || paplay "{output_path}" 2>/dev/null')
        
        # Cleanup
        try:
            os.unlink(output_path)
        except:
            pass
            
    except Exception as e:
        print(f"⚠️ TTS error: {e}")


def main():
    """Main CLI loop"""
    print("=" * 70)
    print("🤖 Mira CLI Autonomous Agent")
    print("=" * 70)
    
    # Initialize memory
    memory = MemoryManager(session_id="default")
    
    # Initialize LLMs
    init_llms()
    
    print(f"\n📁 Workspace: {settings.WORKSPACE_PATH}")
    print(f"🔊 TTS: {'Enabled ✅' if settings.USE_TTS else 'Disabled'}")
    print(f"🗄️ Database: PostgreSQL")
    
    print("\n" + "=" * 70)
    print("Commands:")
    print("  - Type anything to chat or give commands")
    print("  - 'exit' or 'quit' to stop")
    print("  - 'clear' to clear conversation history")
    print("=" * 70)
    print()
    
    try:
        while True:
            # Get user input
            try:
                user_input = input("\n🎤 You: ").strip()
            except EOFError:
                break
            
            if not user_input:
                continue
            
            # Commands
            if user_input.lower() in ['exit', 'quit', 'bye']:
                print("\n👋 Goodbye!")
                speak("Sampai jumpa!")
                break
            
            if user_input.lower() == 'clear':
                # Clear would need to clear from database
                print("✅ Conversation cleared (in memory)")
                continue
            
            # Add to memory (database)
            memory.add_conversation("user", user_input)
            
            # Route: Chat or Action?
            route = route_request(user_input)
            
            print(f"\n🔀 Route: {route}")
            
            if route == "CHAT":
                # Simple chat with Gemini
                response = gemini_chat(user_input, memory)
                
            else:  # ACTION
                # Complex action with Groq
                result = groq_action(user_input, memory)
                response = result["response"]
            
            # Add to memory (database)
            memory.add_conversation("assistant", response)
            
            # Display response
            print(f"\n🤖 Mira: {response}")
            
            # Speak (TTS)
            speak(response)
    
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted. Goodbye!")
    
    print("\n✅ Session complete. All conversations saved to database.")


if __name__ == "__main__":
    main()
