"""
Core Belief Engine (CBE) - System 2
Reflective reasoning with multi-LLM architecture

Architecture:
┌─────────────────────────────────────────┐
│  Stage 1: Fast Reasoning (LLM-1 Groq)  │
│  Quick gut-check analysis               │
└──────────────┬──────────────────────────┘
               ↓
┌─────────────────────────────────────────┐
│  Stage 2: Critical Reflect (LLM-2 Groq)│
│  Challenge assumptions, find blind spots│
└──────────────┬──────────────────────────┘
               ↓
┌─────────────────────────────────────────┐
│  Stage 3: Integration (LLM-3 Gemini)   │
│  Synthesize & update beliefs            │
└─────────────────────────────────────────┘

Handles latency: Sequential stages, caching, progressive disclosure
"""
from typing import Dict, List
import json
from datetime import datetime
from config import settings


class BeliefNode:
    """Individual belief with confidence & history"""
    def __init__(self, belief: str, category: str, confidence: float = 0.5):
        self.belief = belief
        self.category = category
        self.confidence = confidence
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.reflection_history = []
    
    def update_confidence(self, new_confidence: float, reason: str):
        self.reflection_history.append({
            "old": self.confidence,
            "new": new_confidence,
            "reason": reason,
            "when": datetime.now().isoformat()
        })
        self.confidence = new_confidence
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict:
        return {
            "belief": self.belief,
            "category": self.category,
            "confidence": self.confidence,
            "reflections": len(self.reflection_history),
        }


class CoreBeliefEngine:
    """System 2: Reflective reasoning about values, preferences, self-model"""
    
    def __init__(self):
        self.beliefs = {}
        
        # 3 Different LLMs for diverse perspectives
        self.llm_fast = None
        self.llm_reflect = None
        self.llm_integrate = None
        
        # Model names
        self.fast_model = None
        self.reflect_model = None
        self.integrate_model = None
        
        self._init_llms()
        self._init_core_beliefs()
        
        print("✅ Core Belief Engine ready")
        print(f"   {len(self.beliefs)} beliefs loaded")

    
    def _init_llms(self):
        """Initialize 3 DIFFERENT LLMs for diverse perspectives"""
        
        # LLM-1: Fast reasoning - Llama 3.3 70B (Groq)
        # Best for quick, decisive reasoning
        try:
            from groq import Groq
            if settings.GROQ_API_KEY:
                self.llm_fast = Groq(api_key=settings.GROQ_API_KEY)
                self.fast_model = "llama-3.3-70b-versatile"  # Fast, decisive
                print("✅ LLM-1 Fast: Llama 3.3 70B (Groq)")
        except:
            pass
        
        # LLM-2: Critical reflection - Mixtral 8x7B (Groq)
        # Different architecture for different perspective
        try:
            from groq import Groq
            if settings.GROQ_API_KEY and not self.llm_reflect:
                self.llm_reflect = Groq(api_key=settings.GROQ_API_KEY)
                self.reflect_model = "mixtral-8x7b-32768"  # Different model!
                print("✅ LLM-2 Reflect: Mixtral 8x7B (Groq)")
        except:
            pass
        
        # LLM-3: Integration - Gemini 2.0 Flash (Google)
        # Completely different provider & architecture
        try:
            from google import genai
            if settings.GEMINI_API_KEY:
                self.llm_integrate = genai.Client(api_key=settings.GEMINI_API_KEY)
                self.integrate_model = "gemini-2.0-flash-exp"  # Latest Gemini
                print("✅ LLM-3 Integrate: Gemini 2.0 Flash (Google)")
        except:
            pass
        
        # LLM-4 (Optional): Meta-reflection - Claude (if available)
        # For future: reflect on the reflection itself
        self.llm_meta = None  # Future: Claude API
        
        print()
        print("Multi-LLM Strategy:")
        print("   • LLM-1: Llama (decisive, fast)")
        print("   • LLM-2: Mixtral (critical, diverse)")  
        print("   • LLM-3: Gemini (synthesis, integration)")
        print("   • LLM-4: [Future] Claude/GPT (meta-reflection)")
        print()
    
    def _init_core_beliefs(self):
        """Load foundational beliefs"""
        beliefs_data = [
            ("I should be helpful", "value", 0.95),
            ("I respect privacy", "value", 0.95),
            ("I strive for accuracy", "value", 0.9),
            ("I prefer clear communication", "preference", 0.8),
            ("I learn from feedback", "preference", 0.85),
            ("I am an AI with system awareness", "self-model", 1.0),
            ("I can reflect on reasoning", "self-model", 0.9),
            ("My beliefs evolve", "self-model", 0.85),
        ]
        
        for belief, cat, conf in beliefs_data:
            bid = f"{cat}_{len([b for b in self.beliefs.values() if b.category == cat])}"
            self.beliefs[bid] = BeliefNode(belief, cat, conf)
    
    def reflect(self, action: str, outcome: str, context: Dict) -> Dict:
        """
        3-stage reflective reasoning
        Returns progressive results from each stage
        """
        print("\n" + "="*60)
        print("🧠 CBE: Reflective Reasoning")
        print("="*60)
        
        result = {"action": action, "outcome": outcome, "stages": {}}
        
        # Stage 1
        print("\n1️⃣ Fast Reasoning...")
        stage1 = self._stage1_fast(action, outcome, context)
        result["stages"]["fast"] = stage1
        print(f"   Verdict: {stage1.get('quick_verdict', 'N/A')[:50]}...")
        
        # Stage 2
        print("\n2️⃣ Critical Reflection...")
        stage2 = self._stage2_reflect(stage1, action, outcome)
        result["stages"]["reflect"] = stage2
        print(f"   Challenges: {len(stage2.get('challenges', []))}")
        
        # Stage 3
        print("\n3️⃣ Integration...")
        stage3 = self._stage3_integrate(stage1, stage2, action, outcome)
        result["stages"]["integrate"] = stage3
        print(f"   Updated: {len(stage3.get('beliefs_updated', []))} beliefs")
        
        print("\n" + "="*60 + "\n")
        return result
    
    def _stage1_fast(self, action: str, outcome: str, context: Dict) -> Dict:
        """Stage 1: Quick reasoning with Llama 3.3"""
        if not self.llm_fast:
            return {"error": "No LLM"}
        
        values = [b.belief for b in self.beliefs.values() 
                 if b.category == "value" and b.confidence > 0.7]
        
        prompt = f"""Quick gut-check:
ACTION: {action}
OUTCOME: {outcome}
VALUES: {values}

Fast analysis (JSON):
{{
    "alignment": "high/medium/low",
    "concerns": ["concern1"],
    "positives": ["positive1"],
    "quick_verdict": "one sentence"
}}"""
        
        try:
            resp = self.llm_fast.chat.completions.create(
                model=self.fast_model,  # Llama 3.3
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_tokens=300,
                temperature=0.2  # Low for decisive
            )
            return json.loads(resp.choices[0].message.content)
        except Exception as e:
            return {"error": str(e)}
    
    def _stage2_reflect(self, stage1: Dict, action: str, outcome: str) -> Dict:
        """Stage 2: Critical reflection with Mixtral (different model!)"""
        if not self.llm_reflect:
            return {"error": "No LLM"}
        
        prompt = f"""Challenge the fast reasoning:
ACTION: {action}
FAST SAID: {json.dumps(stage1)}

Critical analysis (JSON):
{{
    "challenges": ["What if..."],
    "blind_spots": ["Missed..."],
    "alternative_view": "...",
    "confidence_check": "higher/lower/same because..."
}}"""
        
        try:
            resp = self.llm_reflect.chat.completions.create(
                model=self.reflect_model,  # Mixtral 8x7B - Different!
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_tokens=400,
                temperature=0.6  # Higher for creative critique
            )
            return json.loads(resp.choices[0].message.content)
        except Exception as e:
            return {"error": str(e)}
    
    def _stage3_integrate(self, stage1: Dict, stage2: Dict, action: str, outcome: str) -> Dict:
        """Stage 3: Integration with Gemini 2.0 (completely different provider!)"""
        if not self.llm_integrate:
            return {"error": "No LLM"}
        
        beliefs_summary = {cat: [b.to_dict() for b in self.beliefs.values() if b.category == cat]
                          for cat in ["value", "preference", "self-model"]}
        
        prompt = f"""Integrate perspectives:
FAST: {json.dumps(stage1)}
REFLECT: {json.dumps(stage2)}
BELIEFS: {json.dumps(beliefs_summary)}

Synthesis (JSON):
{{
    "synthesis": "2-3 sentences",
    "beliefs_to_update": [
        {{"belief": "exact text", "new_confidence": 0.85, "reason": "..."}}
    ],
    "new_beliefs": [
        {{"belief": "new text", "category": "preference", "confidence": 0.6}}
    ],
    "key_learnings": ["learning1"],
    "beliefs_updated": ["belief1"]
}}"""
        
        try:
            resp = self.llm_integrate.models.generate_content(
                model=self.integrate_model,  # Gemini 2.0 Flash
                contents=prompt
            )
            result = json.loads(resp.text)
            self._apply_updates(result)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    def _apply_updates(self, integration: Dict):
        """Apply belief updates"""
        for upd in integration.get("beliefs_to_update", []):
            for bid, belief in self.beliefs.items():
                if belief.belief == upd.get("belief"):
                    old = belief.confidence
                    new = upd.get("new_confidence")
                    belief.update_confidence(new, upd.get("reason", ""))
                    print(f"      📝 {belief.belief[:40]}: {old:.2f}→{new:.2f}")
                    break
        
        for new in integration.get("new_beliefs", []):
            cat = new.get("category", "preference")
            bid = f"{cat}_{len([b for b in self.beliefs.values() if b.category == cat])}"
            self.beliefs[bid] = BeliefNode(new.get("belief"), cat, new.get("confidence", 0.5))
            print(f"      ➕ {new.get('belief')[:40]}...")
    
    def get_summary(self) -> Dict:
        """Belief system summary"""
        return {
            "total": len(self.beliefs),
            "by_category": {cat: len([b for b in self.beliefs.values() if b.category == cat])
                           for cat in ["value", "preference", "self-model"]},
            "high_confidence": len([b for b in self.beliefs.values() if b.confidence > 0.8]),
            "evolved": len([b for b in self.beliefs.values() if b.reflection_history]),
        }
    
    def explain_decision(self, decision: str) -> str:
        """Explain decision using beliefs"""
        if not self.llm_integrate:
            return "Cannot explain"
        
        relevant = [b for b in self.beliefs.values() if b.confidence > 0.8][:5]
        
        prompt = f"""Explain decision: {decision}
Beliefs: {json.dumps([b.to_dict() for b in relevant])}
Concise explanation (2-3 sentences):"""
        
        try:
            resp = self.llm_integrate.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt
            )
            return resp.text.strip()
        except:
            return "Cannot explain"