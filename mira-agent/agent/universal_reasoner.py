"""
Universal Reasoner - Context-Aware Intelligence
NO KEYWORDS! Understands from full system context
"""
from typing import Dict, List
import json
from agent.universal_observer import UniversalObserver
from agent.llm import groq_client
from config import settings


class UniversalReasoner:
    """Reasons about user intent with FULL system context"""
    
    def __init__(self):
        self.observer = UniversalObserver()
        self.groq_client = None
        self._init_groq()  # Initialize OUR OWN client
        print("✅ Universal Reasoner initialized")
    
    def _init_groq(self):
        from groq import Groq
        if settings.GROQ_API_KEY:
            self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
    
    def is_groq_ready(self) -> bool:
        return self.groq_client is not None
    
    def understand(self, user_input: str) -> Dict:
        """
        Universal understanding - NO KEYWORDS NEEDED!
        Understands what user wants based on:
        1. User input
        2. Full system state
        3. Context & trends
        """
        
        # Collect full context
        self.observer.collect_context()
        context_summary = self.observer.get_context_summary()
        trends = self.observer.analyze_trends()
        
        # Build comprehensive system prompt
        system_prompt = f"""You are Mira, a universal system observer with GOD MODE access to the computer.

You have COMPLETE knowledge of system state:

{context_summary}

TRENDS:
{json.dumps(trends, indent=2)}

USER INPUT: "{user_input}"

Your task: Understand what the user ACTUALLY wants based on:
1. Their words (input)
2. Current system state (CPU, RAM, battery, processes, etc)
3. Trends (is CPU going up? is memory increasing?)
4. Context (what apps are open? what's active?)

NO KEYWORD MATCHING! Reason intelligently about what user needs.

Examples:

Input: "panas"
Context: CPU 90%, Chrome with 50 tabs
→ User feels computer is hot/slow
→ Action: Close Chrome tabs, reduce CPU load

Input: "lemot"
Context: RAM 98%, swap 80%
→ System is slow due to memory pressure
→ Action: Kill memory-heavy apps

Input: "baterai cepat habis"
Context: Battery 15%, brightness 100%, 30 background apps
→ Battery draining fast
→ Action: Reduce brightness, kill background apps

Input: "lagi ngapain?"
Context: VSCode open, 15 tabs (Stack Overflow, GitHub), clipboard has code
→ User is coding and researching
→ Action: Summarize current work

Respond in JSON:
{{
    "understanding": "what user actually wants (be specific)",
    "reasoning": "why you think this based on context (cite specific metrics)",
    "system_issues": ["issue1", "issue2"],  // current problems detected
    "recommended_actions": [
        {{
            "type": "action_type",
            "params": {{}},
            "reason": "why this action",
            "impact": "expected result"
        }}
    ],
    "response": "Natural Indonesian response to user"
}}

Be INTELLIGENT! Use the context! Don't just match keywords!
"""

        try:
            print("🧠 Reasoning with full context...")
            
            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ],
                response_format={"type": "json_object"},
                max_tokens=1000,
                temperature=0.3,  # Slightly higher for creative reasoning
            )
            
            result = json.loads(response.choices[0].message.content)
            
            print(f"💡 Understanding: {result.get('understanding', 'unknown')}")
            print(f"🤔 Reasoning: {result.get('reasoning', 'unknown')[:100]}...")
            
            return result
            
        except Exception as e:
            print(f"❌ Reasoning error: {e}")
            return {
                "understanding": "Cannot understand - reasoning error",
                "reasoning": str(e),
                "system_issues": [],
                "recommended_actions": [],
                "response": f"Maaf, terjadi error saat memahami: {str(e)}"
            }
    
    def proactive_suggestions(self) -> List[Dict]:
        """
        Proactive suggestions based on system state
        Agent suggests BEFORE user asks!
        """
        
        context = self.observer.context
        suggestions = []
        
        # CPU too high
        cpu = context.get('cpu', {})
        if cpu.get('usage_percent', 0) > 85:
            top_process = context.get('top_cpu', [{}])[0]
            suggestions.append({
                "issue": "High CPU usage",
                "detail": f"CPU at {cpu['usage_percent']:.0f}%, mainly from {top_process.get('name', 'unknown')}",
                "suggestion": f"Tutup atau restart {top_process.get('name', 'unknown')}?",
                "action": {"type": "kill_process", "params": {"name": top_process.get('name')}}
            })
        
        # Memory too high
        mem = context.get('memory', {})
        if mem.get('percent', 0) > 90:
            top_process = context.get('top_memory', [{}])[0]
            suggestions.append({
                "issue": "High memory usage",
                "detail": f"RAM at {mem['percent']:.0f}%, {top_process.get('name', 'unknown')} using {top_process.get('memory_percent', 0):.0f}%",
                "suggestion": f"Restart {top_process.get('name', 'unknown')} untuk free up memory?",
                "action": {"type": "restart_app", "params": {"name": top_process.get('name')}}
            })
        
        # Battery low
        battery = context.get('battery')
        if battery and battery.get('percent', 100) < 20 and not battery.get('plugged'):
            suggestions.append({
                "issue": "Low battery",
                "detail": f"Battery {battery['percent']:.0f}%, {battery.get('time_left_minutes', 0):.0f} minutes left",
                "suggestion": "Aktifkan battery saver dan lower brightness?",
                "action": {"type": "battery_saver", "params": {}}
            })
        
        # Disk space low
        disks = context.get('disk', {})
        for device, info in disks.items():
            if device != 'io' and info.get('percent', 0) > 90:
                suggestions.append({
                    "issue": "Low disk space",
                    "detail": f"{device} {info['percent']:.0f}% full, only {info['free_gb']:.1f}GB free",
                    "suggestion": "Clean temp files dan downloads?",
                    "action": {"type": "disk_cleanup", "params": {"drive": device}}
                })
        
        # User idle for long time
        idle = context.get('idle_time', 0)
        if idle > 1800:  # 30 minutes
            suggestions.append({
                "issue": "User away",
                "detail": f"Idle for {int(idle/60)} minutes",
                "suggestion": "Lock screen untuk security?",
                "action": {"type": "lock_screen", "params": {}}
            })
        
        return suggestions
    
    def get_system_health_report(self) -> Dict:
        """Overall system health assessment"""
        
        context = self.observer.context
        
        # Calculate health score (0-100)
        scores = []
        issues = []
        
        # CPU health
        cpu_usage = context.get('cpu', {}).get('usage_percent', 0)
        if cpu_usage < 50:
            scores.append(100)
        elif cpu_usage < 75:
            scores.append(75)
        else:
            scores.append(50)
            issues.append(f"High CPU usage: {cpu_usage:.0f}%")
        
        # Memory health
        mem_usage = context.get('memory', {}).get('percent', 0)
        if mem_usage < 70:
            scores.append(100)
        elif mem_usage < 85:
            scores.append(70)
        else:
            scores.append(40)
            issues.append(f"High memory usage: {mem_usage:.0f}%")
        
        # Disk health
        disks = context.get('disk', {})
        disk_scores = []
        for device, info in disks.items():
            if device != 'io':
                percent = info.get('percent', 0)
                if percent < 80:
                    disk_scores.append(100)
                elif percent < 90:
                    disk_scores.append(70)
                else:
                    disk_scores.append(30)
                    issues.append(f"Low disk space {device}: {percent:.0f}%")
        if disk_scores:
            scores.append(sum(disk_scores) / len(disk_scores))
        
        # Battery health
        battery = context.get('battery')
        if battery:
            if battery.get('status') == 'critical':
                scores.append(20)
                issues.append(f"Critical battery: {battery['percent']:.0f}%")
            elif battery.get('status') == 'low':
                scores.append(60)
            else:
                scores.append(100)
        
        # Overall health
        health_score = sum(scores) / len(scores) if scores else 50
        
        if health_score >= 80:
            status = "excellent"
        elif health_score >= 60:
            status = "good"
        elif health_score >= 40:
            status = "fair"
        else:
            status = "poor"
        
        return {
            "health_score": round(health_score, 1),
            "status": status,
            "issues": issues,
            "recommendations": self.proactive_suggestions(),
        }
