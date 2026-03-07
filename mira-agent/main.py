# """
# Main Unified CLI - WITH VISION AGENT!
# Pure CLI (no TTS/STT), but with powerful vision capabilities
# """
# from agent.unified_agent import UnifiedAgent
# from memory import MemoryManager, init_database
# from skills.vision_agent import vision_enabled

# def main():
#     print("=" * 70)
#     print("🤖 Mira Desktop Agent - Vision-Powered Edition")
#     print("=" * 70)
    
#     # Initialize
#     print("\n📊 Initializing database...")
#     init_database()
    
#     print("\n🧠 Initializing agent...")
#     agent = UnifiedAgent()
    
#     print("\n💾 Initializing memory...")
#     memory = MemoryManager(session_id="cli_vision")
    
#     # Check vision agent status
#     if vision_enabled():
#         print("\n✅ Vision Agent active (Gemini 2.5 + Vision Agents)")
#     else:
#         print("\n⚠️ Vision Agent not available (install: pip install vision-agents)")
    
#     print()
#     print("=" * 70)
#     print("✅ Ready!")
#     print()
#     print("🎯 VISION-POWERED COMMANDS:")
#     print("  'klik tombol kirim' - Vision finds and clicks button")
#     print("  'post ke facebook: Hello' - Complete workflow with vision")
#     print("  'ketik Hello di search box' - Vision finds box, types")
#     print("  'klik tombol like di post pertama' - Precise clicking")
#     print()
#     print("📂 Other Commands:")
#     print("  'hello' - casual chat")
#     print("  'scroll ke bawah' - scroll screen")
#     print("  'buka google.com' - open browser")
#     print("  'buat file test.txt' - create file")
#     print()
#     print("⚙️ System:")
#     print("  'health' - system health check")
#     print("  'mouse' - show mouse position")
#     print("  'vision' - check vision agent status")
#     print("  'exit' - quit")
#     print()
#     print("💡 Vision Agent uses Gemini 2.5 for PRECISE coordinates!")
#     print("   No more hardcoded positions - AI finds everything!")
#     print("=" * 70)
#     print()
    
#     try:
#         while True:
#             # Get input
#             try:
#                 user_input = input("\n🎤 You: ").strip()
#             except EOFError:
#                 break
            
#             if not user_input:
#                 continue
            
#             # Exit command
#             if user_input.lower() in ['exit', 'quit', 'bye']:
#                 print("\n👋 Goodbye!")
#                 break
            
#             # Health check
#             if user_input.lower() in ['health', 'status']:
#                 report = agent.get_health_report()
#                 print(f"\n📊 Status: {report['status']}")
                
#                 if report['issues']:
#                     print(f"\n⚠️ Issues:")
#                     for issue in report['issues']:
#                         print(f"  - {issue}")
#                 else:
#                     print("\n✅ All systems normal")
                
#                 print(f"\n{report['context']}")
#                 continue
            
#             # Vision agent status
#             if user_input.lower() in ['vision', 'vision status']:
#                 if vision_enabled():
#                     print("\n✅ Vision Agent: Active")
#                     print("   Model: Gemini 2.5 Flash")
#                     print("   Capability: Precise coordinate detection")
#                     print("   Framework: Vision Agents")
#                 else:
#                     print("\n⚠️ Vision Agent: Not available")
#                     print("   Install: pip install vision-agents")
#                     print("   Set: GEMINI_API_KEY in config")
#                 continue
            
#             # Mouse position
#             if user_input.lower() in ['mouse', 'position']:
#                 from skills.vision_control import get_mouse_position
#                 pos = get_mouse_position()
#                 print(f"\n🖱️ Mouse: ({pos[0]}, {pos[1]})")
#                 continue
            
#             # Add to memory
#             memory.add_conversation("user", user_input)
            
#             # Process with unified agent
#             result = agent.process(user_input, memory)
            
#             # Get response
#             response = result.get('response', 'No response')
            
#             # Display
#             print(f"\n🤖 Mira: {response}")
            
#             # Add to memory
#             memory.add_conversation("assistant", response)
    
#     except KeyboardInterrupt:
#         print("\n\n👋 Interrupted. Goodbye!")
    
#     print("\n✅ All conversations saved to database.")


# if __name__ == "__main__":
#     main()