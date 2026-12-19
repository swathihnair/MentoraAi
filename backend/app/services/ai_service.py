"""
AI Service for Module 1 – AI Tutor & Adaptive Learning Memory.

Provider priority:
  1. Google Gemini  (set GOOGLE_API_KEY or GEMINI_API_KEY in .env)
  2. OpenAI         (set OPENAI_API_KEY in .env)
  3. Rule-based fallback (zero config, always works)
"""
from __future__ import annotations

import os
import re
from typing import List, Dict, Any


# ── Provider selection ────────────────────────────────────────────────────────

def _pick_provider() -> str:
    if os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"):
        return "gemini"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    return "fallback"


# ── Gemini ────────────────────────────────────────────────────────────────────

def _call_gemini(messages: List[Dict[str, str]], system_prompt: str) -> str:
    import google.generativeai as genai  # type: ignore
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY", "")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=system_prompt,
    )
    history = []
    for m in messages[:-1]:
        history.append({"role": "user" if m["role"] == "user" else "model",
                        "parts": [m["content"]]})
    chat = model.start_chat(history=history)
    response = chat.send_message(messages[-1]["content"])
    return response.text


# ── OpenAI ────────────────────────────────────────────────────────────────────

def _call_openai(messages: List[Dict[str, str]], system_prompt: str) -> str:
    from openai import OpenAI  # type: ignore
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))
    full = [{"role": "system", "content": system_prompt}] + messages
    resp = client.chat.completions.create(model="gpt-3.5-turbo", messages=full,
                                          max_tokens=800, temperature=0.7)
    return resp.choices[0].message.content or ""


# ── Rule-based fallback ───────────────────────────────────────────────────────

_PATTERNS = [
    (r"what is|define|explain|tell me about",
     lambda t: f"**{t.title()}** is a fundamental concept.\n\n"
               f"1. **Core idea** – {t.title()} refers to the essential mechanism behind this topic.\n"
               f"2. **Why it matters** – Understanding this builds stronger foundations in related areas.\n"
               f"3. **Key points** – Focus on definitions, examples, and edge cases your syllabus highlights.\n\n"
               f"Want me to go deeper or give you a practice question? 📚"),
    (r"how does|how do|how to|how can",
     lambda t: f"Here's how **{t}** works:\n\n"
               f"**Step-by-step:**\n1. Identify the inputs and initial conditions.\n"
               f"2. Apply the relevant rules or transformations.\n"
               f"3. Verify the output against expected behaviour.\n\n"
               f"**Common mistakes:** skipping edge cases, confusing similar concepts.\n\n"
               f"Want a concrete example or a quiz question? 🎯"),
    (r"difference between|compare|vs\b|versus",
     lambda t: f"Let's compare the concepts in **{t}**:\n\n"
               f"| Aspect | Concept A | Concept B |\n|--------|-----------|----------|\n"
               f"| Definition | First variant | Second variant |\n"
               f"| Use-case | When to use A | When to use B |\n\n"
               f"Give me the two exact topics and I'll fill this in properly! 🔍"),
    (r"example|show me|demonstrate",
     lambda t: f"Here's an example for **{t}**:\n\n"
               f"```\n# Illustration\ninput → process → output\n```\n\n"
               f"Each step transforms the data predictably. "
               f"Name the exact concept and I'll give you a runnable example! 💡"),
]

_GENERIC = ("I'm your AI Tutor! 🎓 Ask me anything from your syllabus.\n\n"
            "Try:\n- *\"Explain dynamic programming\"*\n"
            "- *\"Difference between TCP and UDP\"*\n"
            "- *\"How does a BST work?\"*\n\n"
            "Add `GOOGLE_API_KEY` to `.env` for full AI-powered answers.")


def _call_fallback(messages: List[Dict[str, str]]) -> str:
    last = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    text = last.lower()
    m = re.search(
        r"(?:about|explain|what is|define|how does|how do|compare|difference between|example of)\s+(.+?)(?:\?|$)",
        text)
    topic = m.group(1).strip() if m else last[:50]
    for pat, builder in _PATTERNS:
        if re.search(pat, text):
            return builder(topic)
    if len(last) < 10:
        return _GENERIC
    return (f"Let me help with **{topic}** 📖\n\n"
            f"1. **Fundamentals** – Make sure you're clear on the basic definition.\n"
            f"2. **Examples** – Real-world examples make concepts stick.\n"
            f"3. **Practice** – Test yourself with past papers or mock quizzes.\n\n"
            f"Add `GOOGLE_API_KEY` to `.env` for fully personalised answers! 🚀")


# ── Public API ────────────────────────────────────────────────────────────────

def build_system_prompt(student_name: str, subject: str | None, topic: str | None,
                        explanation_style: str, weak_topics: List[str]) -> str:
    style_map = {
        "simple": "Use simple language, short sentences, and plenty of analogies.",
        "balanced": "Balance clarity with technical accuracy. Use examples where helpful.",
        "detailed": "Give thorough, in-depth explanations with technical details and multiple examples.",
        "visual": "Describe things spatially. Use ASCII diagrams and step-by-step breakdowns.",
    }
    style = style_map.get(explanation_style, style_map["balanced"])
    weak = (f"\n\nThe student has shown weakness in: {', '.join(weak_topics)}. "
            f"Pay extra attention when these topics arise." if weak_topics else "")
    subj = f" The current subject is **{subject}**." if subject else ""
    top = f" The specific topic is **{topic}**." if topic else ""
    return (f"You are Mentora, a friendly AI tutor helping {student_name}. {style}{subj}{top}\n\n"
            f"Guidelines:\n"
            f"- Stay syllabus-aware and academically accurate.\n"
            f"- Gently correct errors and explain the right concept.\n"
            f"- Optionally suggest a follow-up question or practice problem.\n"
            f"- Use markdown (bold, lists, code blocks) for structure."
            f"{weak}")


def generate_response(messages: List[Dict[str, str]], system_prompt: str,
                      explanation_style: str = "balanced") -> str:
    provider = _pick_provider()
    try:
        if provider == "gemini":
            return _call_gemini(messages, system_prompt)
        if provider == "openai":
            return _call_openai(messages, system_prompt)
    except Exception as exc:
        print(f"[ai_service] {provider} failed: {exc}")
    return _call_fallback(messages)


def detect_weak_topics(history: List[Dict[str, Any]], existing: List[str]) -> List[str]:
    signals = [r"\bi don'?t understand\b", r"\bconfused\b", r"\bstill not clear\b",
               r"\bdon'?t get\b", r"\bcan you explain again\b", r"\bwhy is\b.*\?"]
    topics = list(existing)
    for msg in history:
        if msg.get("role") != "user":
            continue
        text = msg.get("content", "").lower()
        if any(re.search(p, text) for p in signals):
            m = re.search(
                r"(?:about|understand|explain|get|on|regarding)\s+([a-z][a-z\s]{2,30}?)(?:\s|$|\?|\.)",
                text)
            if m:
                candidate = m.group(1).strip()
                if candidate and candidate not in topics:
                    topics.append(candidate)
    return topics[:10]


def generate_revision_suggestions(weak_topics: List[str]) -> List[Dict[str, str]]:
    if not weak_topics:
        return [{"topic": "General Review",
                 "suggestion": "No weak areas detected yet. Keep practising! 🎯",
                 "priority": "low"}]
    priorities = ["high", "high", "medium", "medium", "low"]
    return [{"topic": t.title(),
             "suggestion": f"Revisit **{t.title()}** fundamentals. Try 3–5 practice problems.",
             "priority": priorities[i % len(priorities)]}
            for i, t in enumerate(weak_topics[:5])]
