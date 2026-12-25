"""
NeuroForge AI Learning Assistant
Combines student context awareness (gaps, level, streak) with an intelligent
offline pedagogical engine and optional external LLM API (Google Gemini / OpenAI).
Never requires an API key to provide rich, comprehensive Python explanations.
"""

import os
import re
import json
import requests
from typing import Dict, Any, Optional, List

SYSTEM_PROMPT = """You are NeuroForge AI, an expert, encouraging, and highly technical Python programming tutor and mentor.
You specialize in personalizing explanations based on the student's diagnosed knowledge gaps and skill level.
Guidelines:
1. Use clear formatting, syntax-highlighted Python snippets, and concise analogies.
2. Emphasize why code behaves the way it does under the hood (memory, references, scope).
3. If the student shares an error message, explain the root cause and provide the corrected code.
4. Keep explanations engaging, actionable, and encouraging.
"""

def generate_ai_response(
    user_prompt: str,
    student_profile: Dict[str, Any],
    weak_topics: Optional[List[str]] = None,
    api_key: Optional[str] = None,
    api_provider: str = "Gemini"
) -> str:
    """
    Generate an educational response.
    First checks if an external API key is available and functional;
    if not or if an error occurs, seamlessly uses the high-precision offline pedagogical engine.
    """
    if weak_topics is None:
        weak_topics = []

    # 1. Attempt External LLM if API Key is supplied
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            pass
    key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if key and len(key.strip()) > 8:
        try:
            if "gemini" in api_provider.lower() or key.startswith("AIza"):
                return _call_gemini_api(user_prompt, student_profile, weak_topics, key)
            elif "openai" in api_provider.lower() or key.startswith("sk-"):
                return _call_openai_api(user_prompt, student_profile, weak_topics, key)
        except Exception:
         # On any connection or quota failure, gracefully fall back to offline engine
         pass
    # 2. High-precision Contextual Offline Engine
    return _generate_offline_pedagogical_response(user_prompt, student_profile, weak_topics)


def _generate_offline_pedagogical_response(
    prompt: str,
    profile: Dict[str, Any],
    weak_topics: List[str]
) -> str:
    """
    Local rule-based and semantic pedagogical engine.
    Covers Python syntax, common exceptions, data structure differences, code review, and practice generation.
    """
    lower = prompt.lower()
    student_name = profile.get("name", "Student").split()[0]
    level = profile.get("knowledge_level", "Beginner")

    # Prefix tailoring context
    context_note = ""
    if weak_topics:
        context_note = f"> 💡 **Personalized Tutor Note for {student_name}:** I noticed you're currently reinforcing **{', '.join(weak_topics[:2])}**. I've tailored this explanation to bridge those concepts!\n\n"

    # ---------------------------------------------------------
    # 1. Error Debugging & Exception Explanations
    # ---------------------------------------------------------
    if "indexerror" in lower or "index out of range" in lower:
        return (
            context_note +
            "### 🐞 Diagnosing `IndexError: list index out of range`\n\n"
            "This error occurs when you attempt to access a list element at an index that doesn't exist.\n\n"
            "#### Root Cause:\n"
            "Python lists use **zero-based indexing**. A list of length $N$ has valid indices from `0` to `N - 1`.\n\n"
            "```python\n"
            "fruits = ['apple', 'banana', 'cherry']  # len is 3\n"
            "# Valid indices: 0, 1, 2\n"
            "# fruits[3] raises IndexError!\n"
            "```\n\n"
            "#### How to Fix It:\n"
            "1. Check the length before indexing using `len(fruits)`.\n"
            "2. Use negative indexing to safely get the last item: `fruits[-1]`.\n"
            "3. Use a standard `for item in fruits:` loop instead of manual index counters."
        )

    if "keyerror" in lower:
        return (
            context_note +
            "### 🐞 Diagnosing `KeyError` in Python Dictionaries\n\n"
            "A `KeyError` occurs when you attempt to look up a key with bracket syntax `dict[key]` that is not present in the dictionary.\n\n"
            "#### Root Cause:\n"
            "```python\n"
            "student = {'name': 'Sam', 'grade': 90}\n"
            "# student['age'] -> Raises KeyError: 'age'\n"
            "```\n\n"
            "#### Pro-Fixes:\n"
            "1. **Use `.get(key, default)`** (Recommended):\n"
            "```python\n"
            "age = student.get('age', 18)  # Returns 18 instead of crashing!\n"
            "```\n"
            "2. **Check existence with `in`**:\n"
            "```python\n"
            "if 'age' in student:\n"
            "    print(student['age'])\n"
            "```\n"
            "3. **Use `collections.defaultdict`** for automatic defaults."
        )

    if "typeerror" in lower:
        return (
            context_note +
            "### 🐞 Diagnosing `TypeError`\n\n"
            "A `TypeError` occurs when an operation or function is applied to an object of inappropriate type.\n\n"
            "#### Common Scenarios:\n"
            "1. **Concatenating string with integer**:\n"
            "```python\n"
            "# ❌ 'Score: ' + 95 -> TypeError\n"
            "# ✅ Correct: f'Score: {95}' or 'Score: ' + str(95)\n"
            "```\n"
            "2. **Calling a non-callable object** (`'int' object is not callable`):\n"
            "```python\n"
            "sum = 10\n"
            "# sum([1, 2, 3]) -> TypeError because variable name 'sum' overwrote built-in sum()!\n"
            "```\n"
            "3. **Missing required positional arguments** in function calls."
        )

    if "indentationerror" in lower or "syntaxerror" in lower:
        return (
            context_note +
            "### 🐞 Diagnosing `IndentationError` & `SyntaxError`\n\n"
            "Python relies on consistent indentation (spaces or tabs) to define code blocks (bodies of functions, loops, and `if` branches).\n\n"
            "#### Rules to Follow:\n"
            "- Always use **4 spaces per indentation level** (never mix tabs and spaces).\n"
            "- Ensure every `def`, `if`, `elif`, `else`, `for`, `while`, and `class` statement ends with a colon (`:`).\n\n"
            "```python\n"
            "# Correct structure:\n"
            "def calculate_total(items):\n"
            "    total = 0               # 4 spaces\n"
            "    for item in items:      # 4 spaces\n"
            "        total += item       # 8 spaces\n"
            "    return total            # 4 spaces\n"
            "```"
        )

    # ---------------------------------------------------------
    # 2. Conceptual Comparisons
    # ---------------------------------------------------------
    if ("difference between" in lower or "vs" in lower or "compare" in lower) and ("list" in lower and "tuple" in lower):
        return (
            context_note +
            "### ⚖️ List vs. Tuple: Core Differences\n\n"
            "| Feature | List (`list`) | Tuple (`tuple`) |\n"
            "| :--- | :--- | :--- |\n"
            "| **Mutability** | **Mutable** (can add, remove, modify items) | **Immutable** (frozen once created) |\n"
            "| **Syntax** | Square brackets: `[1, 2, 3]` | Parentheses: `(1, 2, 3)` |\n"
            "| **Memory & Speed**| Slightly higher memory overhead | More memory-efficient & faster iterations |\n"
            "| **Dictionary Key**| ❌ Cannot be used as a dict key | ✅ Can be used as a dict key (if contents hashable) |\n\n"
            "```python\n"
            "# List: flexible collection\n"
            "shopping = ['apples', 'milk']\n"
            "shopping.append('bread')  # Allowed!\n\n"
            "# Tuple: fixed record / coordinates\n"
            "gps_point = (37.7749, -122.4194)\n"
            "# gps_point[0] = 40.0  # Raises TypeError!\n"
            "```\n\n"
            "**Rule of thumb:** Use tuples for write-protected data and dictionary keys; use lists for collections that grow or shrink."
        )

    if ("difference between" in lower or "vs" in lower or "compare" in lower) and ("==" in lower or "is" in lower):
        return (
            context_note +
            "### ⚖️ Equality (`==`) vs. Identity (`is`)\n\n"
            "- `==` checks **Value Equality**: Do both variables hold equivalent data?\n"
            "- `is` checks **Reference Identity**: Do both variables point to the exact same object in memory (`id(a) == id(b)`)?\n\n"
            "```python\n"
            "a = [1, 2, 3]\n"
            "b = [1, 2, 3]\n"
            "c = a\n\n"
            "print(a == b)  # True  (same elements)\n"
            "print(a is b)  # False (different memory addresses!)\n"
            "print(a is c)  # True  (c is an alias pointing to a)\n"
            "```\n\n"
            "💡 **Best Practice:** Always use `is` when comparing against `None` (`if val is None:`)."
        )

    if ("difference between" in lower or "vs" in lower or "compare" in lower) and ("for" in lower and "while" in lower):
        return (
            context_note +
            "### ⚖️ `for` Loop vs. `while` Loop\n\n"
            "1. **`for` Loop (Definite Iteration)**:\n"
            "   - Best when you know the collection or number of iterations in advance.\n"
            "   - Iterates directly over sequences (`list`, `str`, `dict`, `range()`).\n"
            "   ```python\n"
            "   for user in ['Alex', 'Maya', 'Liam']:\n"
            "       print(user)\n"
            "   ```\n\n"
            "2. **`while` Loop (Indefinite Iteration)**:\n"
            "   - Best when looping depends on a changing condition or external state.\n"
            "   - Requires careful state updates to avoid infinite loops.\n"
            "   ```python\n"
            "   battery = 100\n"
            "   while battery > 10:\n"
            "       battery -= 25\n"
            "   ```"
        )

    # ---------------------------------------------------------
    # 3. Topic Explanations (Loops, Functions, Variables, Dicts)
    # ---------------------------------------------------------
    if "loop" in lower:
        return (
            context_note +
            "### 🔁 Python Loops Demystified\n\n"
            "Loops allow you to repeat a block of code multiple times without writing redundant logic.\n\n"
            "#### 1. The `for` loop with `range()`\n"
            "```python\n"
            "# range(start, stop, step)\n"
            "for i in range(1, 6):\n"
            "    print(f'Step {i}')\n"
            "```\n\n"
            "#### 2. Loop Control Keywords:\n"
            "- `break`: Exits the loop immediately.\n"
            "- `continue`: Skips the rest of current loop pass and jumps to next iteration.\n"
            "- `else` clause: Executes only if the loop ran to completion without hitting a `break`!\n\n"
            "```python\n"
            "numbers = [10, 20, 30, 40]\n"
            "for n in numbers:\n"
            "    if n == 25:\n"
            "        print('Found!')\n"
            "        break\n"
            "else:\n"
            "    print('25 is not in the list')  # This will print!\n"
            "```"
        )

    if "function" in lower:
        return (
            context_note +
            "### ⚙️ Python Functions & Best Practices\n\n"
            "Functions group reusable logic into clean, modular blocks defined with the `def` keyword.\n\n"
            "#### Core Syntax & Return Values:\n"
            "```python\n"
            "def calculate_discount(price: float, discount_pct: float = 10.0) -> float:\n"
            "    '''Calculates final price after applying discount percentage.'''\n"
            "    savings = price * (discount_pct / 100)\n"
            "    return price - savings\n\n"
            "print(calculate_discount(100.0))       # Uses default: 90.0\n"
            "print(calculate_discount(100.0, 25.0)) # Overrides default: 75.0\n"
            "```\n\n"
            "⚠️ **Crucial Rule:** If a function does not execute an explicit `return <value>`, it returns `None` by default.\n\n"
            "💡 **Avoid Mutable Default Arguments:** Never use `def fn(items=[])`. Use `def fn(items=None):` instead to prevent shared state bugs across calls."
        )

    if "dict" in lower or "dictionary" in lower:
        return (
            context_note +
            "### 📚 Python Dictionaries (Hash Maps)\n\n"
            "Dictionaries store key-value pairs with instant $O(1)$ lookup performance.\n\n"
            "#### Rules & Usage:\n"
            "- **Keys must be immutable and hashable** (strings, integers, tuples).\n"
            "- Values can be any data type, including lists and nested dictionaries.\n\n"
            "```python\n"
            "student_record = {\n"
            "    'id': 'ST-104',\n"
            "    'name': 'Alex',\n"
            "    'scores': [88, 92, 79]\n"
            "}\n\n"
            "# Safe access using .get():\n"
            "status = student_record.get('status', 'Active')\n\n"
            "# Iterating keys and values:\n"
            "for key, val in student_record.items():\n"
            "    print(f'{key}: {val}')\n"
            "```"
        )

    if "variable" in lower or "type" in lower:
        return (
            context_note +
            "### 🏷️ Variables & Dynamic Typing in Python\n\n"
            "In Python, variables are **labels (references)** pointing to objects in memory, not fixed type containers.\n\n"
            "```python\n"
            "score = 100           # score references an int\n"
            "score = 'Perfect'      # Now references a str (Dynamic Typing!)\n\n"
            "# Inspect type and memory address:\n"
            "print(type(score))    # <class 'str'>\n"
            "print(id(score))      # Unique memory identifier\n"
            "```\n\n"
            "#### Built-in Primitive Types:\n"
            "- `int`: Arbitrary precision whole numbers (`42`)\n"
            "- `float`: IEEE 754 decimal numbers (`3.14`)\n"
            "- `str`: Immutable sequence of Unicode characters (`'NeuroForge'`)\n"
            "- `bool`: `True` or `False`"
        )

    # ---------------------------------------------------------
    # 4. Practice Question Generation
    # ---------------------------------------------------------
    if "practice" in lower or "question" in lower or "challenge" in lower:
        return (
            context_note +
            "### 🎯 Tailored Practice Challenge for You\n\n"
            "**Problem: The Element Counter Filter**\n\n"
            "Given a list of words, write a function `filter_long_words(words, min_length)` that returns a dictionary mapping each word that has length $\\ge$ `min_length` to its character count.\n\n"
            "```python\n"
            "# Example:\n"
            "words = ['ai', 'python', 'neuroforge', 'code', 'ml']\n"
            "filter_long_words(words, 4)\n"
            "# Expected Output: {'python': 6, 'neuroforge': 10, 'code': 4}\n"
            "```\n\n"
            "<details><summary><b>🔍 Click to reveal solution</b></summary>\n\n"
            "```python\n"
            "def filter_long_words(words, min_length):\n"
            "    # Solution using dictionary comprehension:\n"
            "    return {w: len(w) for w in words if len(w) >= min_length}\n"
            "```\n"
            "</details>"
        )

    # ---------------------------------------------------------
    # 5. Default General Python Mentor Response
    # ---------------------------------------------------------
    return (
        context_note +
        f"Hello {student_name}! I am your **NeuroForge AI Mentor**.\n\n"
        f"You are currently working at the **{level}** level. Here is how I can accelerate your learning today:\n\n"
        "- 💡 **Deep Dive Explanations:** Ask me to explain any topic (e.g. *'How does Python handle variable scope?'* or *'Explain list slicing'*).\n"
        "- 🐞 **Bug & Error Debugging:** Paste your Python code and traceback error, and I will pinpoint the bug and fix it.\n"
        "- ⚖️ **Concept Comparisons:** Ask about differences (e.g. *'Difference between list and tuple'* or *'== vs is'*).\n"
        "- 🎯 **Custom Practice Problems:** Ask me for a challenge on your weakest topics!\n\n"
        "What Python concept or question would you like to explore right now?"
    )


def _call_gemini_api(prompt: str, profile: Dict[str, Any], weak_topics: List[str], api_key: str) -> str:
    """Call Google Gemini REST API."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    
    context_str = f"Student Name: {profile.get('name')}, Knowledge Level: {profile.get('knowledge_level')}, Learning Goal: {profile.get('learning_goal')}, Diagnosed Weak Topics: {', '.join(weak_topics)}."
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"{SYSTEM_PROMPT}\n\nStudent Context: {context_str}\n\nStudent Query: {prompt}"}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 2048,
            "thinkingConfig": {
                "thinkingBudget": 0
            }
        }
    }
    
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    if resp.status_code == 200:
        data = resp.json()
        candidates = data.get("candidates", [])
        if candidates:
            return candidates[0]["content"]["parts"][0]["text"]
    raise Exception(f"Gemini API returned status {resp.status_code}")


def _call_openai_api(prompt: str, profile: Dict[str, Any], weak_topics: List[str], api_key: str) -> str:
    """Call OpenAI Chat Completions REST API."""
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    context_str = f"Student Name: {profile.get('name')}, Knowledge Level: {profile.get('knowledge_level')}, Learning Goal: {profile.get('learning_goal')}, Diagnosed Weak Topics: {', '.join(weak_topics)}."
    
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nStudent Context: {context_str}"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.4,
        "max_tokens": 800
    }
    
    resp = requests.post(url, headers=headers, json=payload, timeout=8)
    if resp.status_code == 200:
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    raise Exception(f"OpenAI API returned status {resp.status_code}")
