"""
Demo: Reasoning Agent
Test true agent that reasons about screen
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from skills.reasoning_agent import execute_goal

print("=" * 70)
print("🤖 Reasoning Agent Demo")
print("=" * 70)
print()

print("This agent:")
print("  • Sees your screen (vision)")
print("  • Thinks what to do (reasoning)")
print("  • Acts with mouse/keyboard")
print("  • Loops until goal achieved")
print()
print("⚠️ Make sure Gemini API key is set in config!")
print()

# Demo 1: Simple task
print("Demo 1: Open Calculator")
print("-" * 70)
print()

input("Make sure you're on desktop. Press Enter...")

result = execute_goal(
    goal="Open the Calculator app",
    verbose=True
)

print()
print(f"Result: {result}")
print()

if result.get("success"):
    print("✅ Task completed!")
    print(f"   Took {result['steps']} steps")
else:
    print(f"❌ Task failed: {result.get('error')}")

print()
input("Press Enter for next demo...")

# Demo 2: Browser task
print("\nDemo 2: Google Search")
print("-" * 70)
print()

input("Make sure browser is open. Press Enter...")

result = execute_goal(
    goal="Search Google for 'artificial intelligence'",
    verbose=True
)

print()
print(f"Result: {result}")
print()

# Demo 3: Complex task (if wanted)
print("\nDemo 3: Facebook Post (Optional)")
print("-" * 70)
print()

do_facebook = input("Try Facebook post? Make sure logged in! (y/n): ")

if do_facebook.lower() == 'y':
    result = execute_goal(
        goal="Post 'Hello from reasoning agent! 🤖' to Facebook",
        verbose=True
    )
    
    print()
    print(f"Result: {result}")

print()
print("=" * 70)
print("✅ Demo Complete!")
print("=" * 70)
print()

print("The agent:")
print("  • Analyzed screen with vision")
print("  • Reasoned about what to do")
print("  • Acted with simple tools")
print("  • Adapted to situation")
print()

print("This is the FUTURE of AI agents!")
print("No hardcoded functions, pure reasoning! 🎯")
print()