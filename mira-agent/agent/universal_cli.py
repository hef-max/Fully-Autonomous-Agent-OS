"""
Universal CLI - Context-Aware Interface
NO KEYWORDS! Understands from full system context
"""
import sys
from memory import MemoryManager
from agent.universal_reasoner import UniversalReasoner
from agent.system_actions import SystemActions
from agent.llm import init_llms


def execute_recommended_action(action: dict) -> dict:
    """Execute an action recommended by the reasoner"""
    action_type = action.get("type")
    params = action.get("params", {})
    
    # Map to system actions
    action_map = {
        "kill_process": SystemActions.kill_process,
        "restart_app": SystemActions.restart_app,
        "set_brightness": SystemActions.set_brightness,
        "battery_saver": SystemActions.battery_saver_mode,
        "close_chrome_tabs": SystemActions.close_chrome_tabs,
        "disk_cleanup": SystemActions.disk_cleanup,
        "lock_screen": SystemActions.lock_screen,
        "optimize_performance": SystemActions.optimize_performance,
    }
    
    executor = action_map.get(action_type)
    if executor:
        return executor(**params)
    
    return {"success": False, "error": f"Unknown action: {action_type}"}


def main():
    """Universal CLI - Main loop"""
    print("=" * 70)
    print("🌟 Mira Universal Agent - GOD MODE")
    print("=" * 70)
    print()
    print("Context-Aware Intelligence:")
    print("  - Understands from full system state")
    print("  - NO keywords needed!")
    print("  - Proactive suggestions")
    print()
    
    # Initialize
    print("🔧 Initializing...")
    memory = MemoryManager(session_id="universal")
    reasoner = UniversalReasoner()
    
    # Init LLMs
    try:
        init_llms()
    except:
        print("⚠️ LLM init failed, some features may not work")
    
    print()
    print("=" * 70)
    print("✅ Universal Agent Ready!")
    print()
    print("Try these:")
    print("  'panas' - if computer is hot")
    print("  'lemot' - if system is slow")
    print("  'baterai cepat habis' - battery draining")
    print("  'lagi ngapain?' - what am I doing?")
    print("  'health' - system health report")
    print("  'exit' - quit")
    print("=" * 70)
    print()
    
    try:
        while True:
            # Get input
            try:
                user_input = input("\n🎤 You: ").strip()
            except EOFError:
                break
            
            if not user_input:
                continue
            
            # Commands
            if user_input.lower() in ['exit', 'quit', 'bye']:
                print("\n👋 Goodbye!")
                break
            
            # Health report command
            if user_input.lower() in ['health', 'status', 'check']:
                print("\n🏥 Running system health check...")
                report = reasoner.get_system_health_report()
                
                print(f"\n📊 Health Score: {report['health_score']}/100 [{report['status'].upper()}]")
                
                if report['issues']:
                    print(f"\n⚠️ Issues ({len(report['issues'])}):")
                    for issue in report['issues']:
                        print(f"  - {issue}")
                
                if report['recommendations']:
                    print(f"\n💡 Recommendations ({len(report['recommendations'])}):")
                    for rec in report['recommendations']:
                        print(f"  - {rec['suggestion']}")
                        print(f"    ({rec['detail']})")
                
                continue
            
            # Proactive check command
            if user_input.lower() in ['suggest', 'recommendations', 'help']:
                print("\n🔍 Analyzing system...")
                suggestions = reasoner.proactive_suggestions()
                
                if suggestions:
                    print(f"\n💡 Found {len(suggestions)} suggestions:")
                    for i, sug in enumerate(suggestions, 1):
                        print(f"\n{i}. {sug['issue']}")
                        print(f"   {sug['detail']}")
                        print(f"   💬 {sug['suggestion']}")
                else:
                    print("\n✅ System looks good! No suggestions.")
                
                continue
            
            # Add to memory
            memory.add_conversation("user", user_input)
            
            # Universal understanding
            print("\n🧠 Understanding with full context...")
            result = reasoner.understand(user_input)
            
            # Show understanding
            print(f"\n💡 I understand: {result.get('understanding', 'unclear')}")
            print(f"🤔 Reasoning: {result.get('reasoning', 'N/A')[:200]}...")
            
            # System issues detected
            issues = result.get('system_issues', [])
            if issues:
                print(f"\n⚠️ Detected issues:")
                for issue in issues:
                    print(f"  - {issue}")
            
            # Recommended actions
            actions = result.get('recommended_actions', [])
            if actions:
                print(f"\n🎯 Recommended actions:")
                for i, action in enumerate(actions, 1):
                    print(f"  {i}. {action.get('reason', 'Unknown')}")
                    print(f"     → {action.get('impact', 'Unknown impact')}")
                
                # Ask to execute
                if len(actions) == 1:
                    confirm = input("\n Execute this action? (y/n): ").strip().lower()
                    if confirm == 'y':
                        print("\n⚙️ Executing...")
                        exec_result = execute_recommended_action(actions[0])
                        if exec_result.get('success'):
                            print(f"✅ {exec_result.get('message', 'Done')}")
                        else:
                            print(f"❌ {exec_result.get('error', 'Failed')}")
                else:
                    choice = input(f"\nExecute which action? (1-{len(actions)}, 0=none): ").strip()
                    if choice.isdigit() and 1 <= int(choice) <= len(actions):
                        print("\n⚙️ Executing...")
                        exec_result = execute_recommended_action(actions[int(choice)-1])
                        if exec_result.get('success'):
                            print(f"✅ {exec_result.get('message', 'Done')}")
                        else:
                            print(f"❌ {exec_result.get('error', 'Failed')}")
            
            # Natural response
            response = result.get('response', 'Tidak ada respons')
            print(f"\n🤖 Mira: {response}")
            
            # Add to memory
            memory.add_conversation("assistant", response)
    
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted. Goodbye!")
    
    print("\n✅ Session complete.")


if __name__ == "__main__":
    main()
