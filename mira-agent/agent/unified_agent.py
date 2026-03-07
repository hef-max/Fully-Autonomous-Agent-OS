"""
Unified Agent - Single Ultimate Agent
Combines: Universal Observer + All Skills + Smart Routing + CBE + WM
NOW WITH SYSTEM 2!
"""
from typing import Dict
import json
from agent.universal_observer import UniversalObserver
from agent.core_belief_engine import CoreBeliefEngine
from agent.world_model import WorldModel
from agent.executor import execute_action
from config import settings


class UnifiedAgent:
    """
    Single ultimate agent with System 2:
    1. Universal Observer - System monitoring
    2. Core Belief Engine - Reflective reasoning
    3. World Model - Environment & user understanding
    4. All skills - Browser, files, code, vision
    5. Smart routing - Chat vs action vs system help
    """
    
    def __init__(self):
        # System 1: Fast, reactive
        self.observer = UniversalObserver()
        
        # System 2: Slow, reflective
        print("\n🧠 Initializing System 2...")
        self.cbe = CoreBeliefEngine()  # Reflective reasoning
        self.wm = WorldModel()          # World understanding
        
        # LLMs for System 1 routing
        self.groq_client = None
        self.gemini_client = None
        
        self._init_llms()
        
        print("\n✅ Unified Agent initialized")
        print(f"   System 1: Universal Observer + Skills")
        print(f"   System 2: CBE ({self.cbe.get_summary()['total']} beliefs) + WM")

    
    def _init_llms(self):
        """Initialize LLM clients"""
        # Groq for actions & reasoning
        try:
            from groq import Groq
            if settings.GROQ_API_KEY:
                self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
                print("✅ Groq connected")
        except Exception as e:
            print(f"⚠️ Groq: {e}")
        
        # Gemini for casual chat
        try:
            from google import genai
            if settings.GEMINI_API_KEY:
                self.gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
                print("✅ Gemini connected")
        except Exception as e:
            print(f"⚠️ Gemini: {e}")
    
    def process(self, user_input: str, memory) -> Dict:
        """
        Process user input with FULL intelligence:
        1. Collect system context
        2. Understand intent (casual vs action vs system issue)
        3. Execute appropriately
        """
        
        # Collect fresh context
        self.observer.collect_context()
        context_summary = self.observer.get_context_summary()
        
        # Smart routing based on input + context
        intent = self._classify_intent(user_input, context_summary)
        
        print(f"🔀 Intent: {intent}")
        
        if intent == "CASUAL_CHAT":
            return self._casual_chat(user_input, memory)
        
        elif intent == "SYSTEM_ISSUE":
            return self._handle_system_issue(user_input, context_summary, memory)
        
        elif intent == "ACTION":
            return self._execute_action(user_input, context_summary, memory)
        
        else:
            return {"response": "Tidak dapat memahami request"}
    
    def _classify_intent(self, user_input: str, context: str) -> str:
        """
        Smart classification using context:
        - CASUAL_CHAT: "hello", "apa kabar", general conversation
        - SYSTEM_ISSUE: "panas", "lemot", "baterai habis" (system problems)
        - ACTION: "buka browser", "buat file", specific tasks
        """
        
        if not self.groq_client:
            # Fallback to simple keyword matching
            action_keywords = ['buat', 'buka', 'jalankan', 'install', 'search', 'cari']
            if any(k in user_input.lower() for k in action_keywords):
                return "ACTION"
            return "CASUAL_CHAT"
        
        try:
            # Use LLM for smart classification with context
            prompt = f"""Classify user intent:

User: "{user_input}"

System Context:
{context}

Classify as:
1. CASUAL_CHAT - greetings, general questions, small talk (ignore system context)
2. SYSTEM_ISSUE - user complaining about system (panas, lemot, baterai, etc)
3. ACTION - user wants specific action (buka browser, buat file, etc)

Respond ONLY with: CASUAL_CHAT or SYSTEM_ISSUE or ACTION

Examples:
"hello" → CASUAL_CHAT
"panas" (CPU 90%) → SYSTEM_ISSUE
"buka chrome" → ACTION
"lemot" (RAM 95%) → SYSTEM_ISSUE
"ceritakan joke" → CASUAL_CHAT
"""
            
            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                temperature=0.1
            )
            
            result = response.choices[0].message.content.strip()
            if result in ["CASUAL_CHAT", "SYSTEM_ISSUE", "ACTION"]:
                return result
            
        except Exception as e:
            print(f"⚠️ Classification error: {e}")
        
        return "CASUAL_CHAT"
    
    def _casual_chat(self, user_input: str, memory) -> Dict:
        """Handle casual conversation (ignore system context)"""
        
        if not self.gemini_client:
            return {"response": "Halo! Gimana bisa bantu?"}
        
        try:
            # Build conversation context (NOT system context)
            context = "Kamu adalah Mira, asisten AI yang ramah.\n\n"
            
            recent = memory.get_recent_conversations(limit=5)
            for msg in recent:
                role = "User" if msg["role"] == "user" else "Mira"
                context += f"{role}: {msg['content']}\n"
            
            context += f"User: {user_input}\nMira:"
            
            print("💬 Gemini processing...")
            response = self.gemini_client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=context
            )
            
            return {"response": response.text.strip()}
            
        except Exception as e:
            return {"response": f"Error: {e}"}
    
    def _handle_system_issue(self, user_input: str, context: str, memory) -> Dict:
        """
        Handle system issues with context awareness
        User said "panas", "lemot", etc - understand and fix
        """
        
        if not self.groq_client:
            return {"response": "Groq API not available"}
        
        try:
            # Use full context to understand and suggest fixes
            prompt = f"""User has a system issue.

User complaint: "{user_input}"

System Context:
{context}

Understand the issue and recommend actions.

Available actions:
- kill_process: {{"name": "chrome.exe"}}
- restart_app: {{"name": "chrome.exe"}}
- set_brightness: {{"percent": 50}}
- battery_saver: {{"enable": true}}
- file_write: {{"path": "file.txt", "content": "..."}}
- file_read: {{"path": "file.txt"}}
- browser_open: {{"url": "https://google.com"}}
- browser_search: {{"query": "..."}}
- code_run: {{"code": "..."}}
... (all previous skills)

Respond in JSON:
{{
    "understanding": "what's wrong",
    "issue_detected": "CPU high" or "RAM full" etc,
    "recommended_actions": [
        {{"type": "kill_process", "params": {{"name": "chrome.exe"}}, "reason": "why"}}
    ],
    "response": "Indonesian explanation to user"
}}"""

            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_tokens=800,
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            
            print(f"💡 Understanding: {result.get('understanding', '')}")
            print(f"⚠️ Issue: {result.get('issue_detected', '')}")
            
            # Show recommendations
            actions = result.get('recommended_actions', [])
            if actions:
                print(f"🎯 Recommended {len(actions)} action(s)")
            
            response_text = result.get('response', '')
            
            # Auto-execute if single simple action
            if len(actions) == 1:
                action = actions[0]
                print(f"⚙️ Auto-executing: {action.get('type')}")
                
                exec_result = execute_action(
                    action.get('type'),
                    action.get('params', {}),
                    memory
                )
                
                if exec_result and exec_result.get('success'):
                    response_text += f"\n\n✅ {exec_result.get('message', 'Done')}"
                elif exec_result:
                    response_text += f"\n\n⚠️ {exec_result.get('error', 'Failed')}"
            
            return {
                "response": response_text,
                "actions_taken": actions
            }
            
        except Exception as e:
            print(f"❌ System issue handling error: {e}")
            return {"response": f"Error: {e}"}
    
    def _execute_action(self, user_input: str, context: str, memory) -> Dict:
        """
        Execute specific action (buka browser, buat file, etc)
        With MIRA OS support!
        """
        
        if not self.groq_client:
            return {"response": "Groq API not available"}
        
        try:
            # Plan action with context
            prompt = f"""User wants an action.

    User: "{user_input}"

    System Context (ALREADY AVAILABLE):
    {context}

    IMPORTANT DECISION:
    1. If user asks for INFORMATION already in context → Use "answer_only"
    2. If user wants to DO something → Choose appropriate action

    Available actions:
    - answer_only: {{}} - Use when just answering from context

    FILE OPERATIONS:
    - file_write: {{"path": "file.txt", "content": "text"}}
    - file_read: {{"path": "file.txt"}}
    - file_list: {{"path": "."}}
    - dir_create: {{"path": "folder"}}
    - code_run: {{"code": "print('hello')"}}

    MIRA OS (Human-like control - BEST for complex tasks!):
    - os_facebook_post: {{"text": "Status text"}} - Post to Facebook like human
    - mira_execute: {{"task": "Any complex task"}} - Agent acts like human
    - os_file_create: {{"path": "file.txt", "content": "text"}}
    - os_browser_open: {{"url": "google.com"}}

    HUMAN CONTROL (Manual):
    - human_click: {{"x": 500, "y": 300}} - Click at position
    - human_type: {{"text": "Hello", "speed": "normal"}} - Type text
    - human_scroll: {{"direction": "down", "amount": 3}} - Scroll

    BROWSER:
    - browser_search: {{"query": "google.com"}}

    OTHER:
    - mira_look: {{"question_en": "What's on screen?"}}

    Respond in JSON:
    {{
        "action": "action_type",
        "params": {{"param": "value"}},
        "response": "Indonesian response"
    }}

    EXAMPLES:
    User: "post ke facebook: Hello"
    → {{"action": "os_facebook_post", "params": {{"text": "Hello"}}, "response": "Posting 'Hello' ke Facebook..."}}

    User: "buka google.com"
    → {{"action": "os_browser_open", "params": {{"url": "google.com"}}, "response": "Membuka google.com..."}}

    User: "buat folder Projects"
    → {{"action": "os_folder_create", "params": {{"path": "Projects"}}, "response": "Membuat folder Projects..."}}

    User: "scroll ke bawah"
    → {{"action": "human_scroll", "params": {{"direction": "down", "amount": 3}}, "response": "Scrolling ke bawah..."}}

    User: "informasi CPU"
    → {{"action": "answer_only", "params": {{}}, "response": "CPU usage: {{context.cpu}}%"}}

    IMPORTANT: 
    - PREFER os_* actions (agent acts like human!)
    - Use mira_execute for complex tasks
    - Use human_* only for manual coordinates
    """

            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_tokens=500,
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            
            action_type = result.get("action", "")
            params = result.get("params", {})
            response_text = result.get("response", "")
            
            print(f"🎯 Action: {action_type}")
            
            # Execute action (skip if answer_only)
            if action_type == "answer_only":
                # Just return the response, no execution needed
                return {"response": response_text}
            
            # Execute actual action
            exec_result = execute_action(action_type, params, memory)
            
            # Add result to response
            if exec_result:
                if exec_result.get('success'):
                    # Success message
                    success_msg = exec_result.get('message', 'Done')
                    response_text += f"\n\n✅ {success_msg}"
                else:
                    # Error message
                    error_msg = exec_result.get('error', 'Failed')
                    response_text += f"\n\n❌ {error_msg}"
            
            return {
                "response": response_text,
                "action_result": exec_result
            }
            
        except Exception as e:
            print(f"❌ Action execution error: {e}")
            import traceback
            traceback.print_exc()
            return {"response": f"Error: {e}"}
        
    def get_health_report(self) -> Dict:
        """Quick system health check"""
        context = self.observer.context
        
        issues = []
        
        # Check CPU
        cpu = context.get('cpu', {}).get('usage_percent', 0)
        if cpu > 80:
            issues.append(f"CPU high: {cpu:.0f}%")
        
        # Check RAM
        mem = context.get('memory', {}).get('percent', 0)
        if mem > 85:
            issues.append(f"RAM high: {mem:.0f}%")
        
        # Check battery
        battery = context.get('battery')
        if battery and battery.get('percent', 100) < 20:
            issues.append(f"Battery low: {battery['percent']:.0f}%")
        
        # Check disk
        disks = context.get('disk', {})
        for device, info in disks.items():
            if device != 'io' and info.get('percent', 0) > 90:
                issues.append(f"Disk {device} full: {info['percent']:.0f}%")
        
        if issues:
            status = "Issues detected"
        else:
            status = "All good"
        
        return {
            "status": status,
            "issues": issues,
            "context": self.observer.get_context_summary()
        }
    
    def get_beliefs_summary(self) -> Dict:
        """Access CBE beliefs"""
        return self.cbe.get_summary()
    
    def explain_decision(self, decision: str) -> str:
        """Use CBE to explain decision"""
        return self.cbe.explain_decision(decision)
    
    def get_world_model_state(self) -> Dict:
        """Access WM state"""
        return self.wm.get_summary()
    
    def get_system2_status(self) -> Dict:
        """Get full System 2 status"""
        return {
            "cbe": self.cbe.get_summary(),
            "wm": self.wm.get_summary(),
            "observer": {
                "cpu": self.observer.context.get('cpu', {}).get('usage_percent', 0),
                "memory": self.observer.context.get('memory', {}).get('percent', 0),
            }
        }