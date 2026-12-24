"""
NeuroForge Educational Content Repository
Detailed lessons, syntax blueprints, interactive code examples, pitfalls, and best practices.
"""

LESSONS = {
    "Variables and Data Types": {
        "title": "Variables, Dynamic Typing & Data Types",
        "topic": "Variables and Data Types",
        "estimated_minutes": 15,
        "difficulty": "Beginner",
        "summary": "Master Python's memory model, dynamic typing, built-in primitive types, type casting, and string immutability.",
        "prerequisites": "None",
        "sections": [
            {
                "title": "1. Python's Memory Model & Dynamic Typing",
                "content": (
                    "In Python, variables are not typed boxes storing values; they are **named references** "
                    "(labels) pointing to objects in memory.\n\n"
                    "Because Python is dynamically typed, the type is bound to the object, not the variable name. "
                    "You can rebind any name to any object at runtime without declaring types."
                ),
                "code": (
                    "# Rebinding variables dynamically\n"
                    "x = 42                 # x points to an int object\n"
                    "print(type(x))         # Output: <class 'int'>\n\n"
                    "x = 'NeuroForge AI'    # x now points to a str object\n"
                    "print(type(x))         # Output: <class 'str'>\n"
                )
            },
            {
                "title": "2. Numeric Types & Division Quirks",
                "content": (
                    "Python has three main numeric types: `int`, `float`, and `complex`.\n"
                    "- True division (`/`) always returns a `float` (e.g. `10 / 2 = 5.0`).\n"
                    "- Floor division (`//`) truncates towards negative infinity (e.g. `7 // 2 = 3`, `-7 // 2 = -4`).\n"
                    "- Modulo (`%`) yields the remainder (`7 % 2 = 1`)."
                ),
                "code": (
                    "print(7 / 2)   # 3.5 (standard float division)\n"
                    "print(7 // 2)  # 3   (floor division)\n"
                    "print(7 % 2)   # 1   (remainder)\n"
                    "print(2 ** 3)  # 8   (exponentiation)\n"
                )
            },
            {
                "title": "3. String Immutability & Methods",
                "content": (
                    "Strings (`str`) in Python are **immutable**. Once created in memory, they cannot be modified in place. "
                    "Calling string methods such as `.upper()`, `.replace()`, or `.strip()` does NOT change the original string; "
                    "it returns a brand new string."
                ),
                "code": (
                    "msg = 'hello neuroforge'\n"
                    "new_msg = msg.upper()  # Must reassign or capture\n\n"
                    "print(msg)      # Still 'hello neuroforge'\n"
                    "print(new_msg)  # 'HELLO NEUROFORGE'\n"
                )
            },
            {
                "title": "4. Common Traps & Pro-Tips",
                "content": (
                    "⚠️ **Trap:** Comparing floats directly using `==`. Due to IEEE 754 precision, `0.1 + 0.2 == 0.3` is `False`. "
                    "Always use `math.isclose()` when comparing floating point numbers.\n\n"
                    "💡 **Pro-Tip:** Use multiple assignment for clean swapping: `a, b = b, a` without needing a temp variable."
                ),
                "code": (
                    "import math\n"
                    "a, b = 0.1 + 0.2, 0.3\n"
                    "print(a == b)                 # False!\n"
                    "print(math.isclose(a, b))     # True! Safe float comparison\n"
                )
            }
        ]
    },
    "Conditional Statements": {
        "title": "Conditional Statements & Logical Branching",
        "topic": "Conditional Statements",
        "estimated_minutes": 20,
        "difficulty": "Beginner to Intermediate",
        "summary": "Master Boolean logic, truthy and falsy values, short-circuit evaluation, ternary expressions, and chained comparisons.",
        "prerequisites": "Variables and Data Types",
        "sections": [
            {
                "title": "1. if-elif-else Flow",
                "content": (
                    "Conditional statements steer execution along different paths. Python evaluates conditions sequentially; "
                    "the first branch whose predicate evaluates to `True` runs, and all subsequent `elif` and `else` blocks are skipped."
                ),
                "code": (
                    "score = 82\n"
                    "if score >= 90:\n"
                    "    grade = 'A'\n"
                    "elif score >= 80:\n"
                    "    grade = 'B'  # Matches here; rest are skipped!\n"
                    "elif score >= 70:\n"
                    "    grade = 'C'\n"
                    "else:\n"
                    "    grade = 'F'\n"
                    "print(f'Grade: {grade}')\n"
                )
            },
            {
                "title": "2. Truthy & Falsy Concepts",
                "content": (
                    "Any object in Python can be evaluated in a boolean context. "
                    "Falsy objects include: `None`, `False`, numeric zeros (`0`, `0.0`), and empty sequences/collections (`''`, `[]`, `()`, `{}`).\n"
                    "All other values are Truthy."
                ),
                "code": (
                    "users = []  # Empty list is falsy\n"
                    "if not users:\n"
                    "    print('No active users found!')\n\n"
                    "# Idiomatic Python: avoid `if len(users) == 0:`\n"
                )
            },
            {
                "title": "3. Short-Circuit Evaluation & Operator Precedence",
                "content": (
                    "Python uses short-circuiting: in `A and B`, if `A` is False, `B` is never evaluated. "
                    "In `A or B`, if `A` is True, `B` is never evaluated. This prevents errors like division by zero or index out of bounds."
                ),
                "code": (
                    "divisor = 0\n"
                    "# Safe: divisor != 0 is False, so 100 / divisor is never evaluated\n"
                    "if divisor != 0 and 100 / divisor > 5:\n"
                    "    print('Divided successfully')\n"
                    "else:\n"
                    "    print('Short-circuit protected from ZeroDivisionError')\n"
                )
            },
            {
                "title": "4. Pythonic Ternary Expressions",
                "content": (
                    "Python provides inline ternary expressions: `<expr1> if <condition> else <expr2>`."
                ),
                "code": (
                    "status = 'Authorized' if is_admin else 'Restricted'\n"
                    "max_val = x if x > y else y\n"
                )
            }
        ]
    },
    "Loops": {
        "title": "Iteration, Loops & Flow Control",
        "topic": "Loops",
        "estimated_minutes": 25,
        "difficulty": "Intermediate",
        "summary": "Master for-in loops, while loops, range generation, break, continue, and the unique Python for-else construct.",
        "prerequisites": "Variables and Data Types, Conditional Statements",
        "sections": [
            {
                "title": "1. The for-in Loop & range()",
                "content": (
                    "Python's `for` loop is a collection iterator (foreach). It steps through any iterable object.\n"
                    "`range(start, stop, step)` generates a sequence of integers: start (inclusive), stop (exclusive), step (stride)."
                ),
                "code": (
                    "# Step by 2 backwards\n"
                    "for i in range(10, 0, -2):\n"
                    "    print(i, end=' ')  # 10 8 6 4 2\n"
                    "print()\n"
                )
            },
            {
                "title": "2. while Loops & Guard Conditions",
                "content": (
                    "A `while` loop runs as long as its condition remains True. Be careful to increment or update state "
                    "inside the loop body to avoid infinite loops."
                ),
                "code": (
                    "attempts = 0\n"
                    "max_attempts = 3\n"
                    "while attempts < max_attempts:\n"
                    "    attempts += 1\n"
                    "    print(f'Attempt {attempts} of {max_attempts}')\n"
                )
            },
            {
                "title": "3. break, continue, and for-else",
                "content": (
                    "- `break`: Terminate the loop immediately.\n"
                    "- `continue`: Skip the rest of current iteration and jump to next.\n"
                    "- `else` on a loop: Executes ONLY if the loop finishes without encountering a `break`!"
                ),
                "code": (
                    "target = 7\n"
                    "for num in [2, 4, 6, 8]:\n"
                    "    if num == target:\n"
                    "        print('Found!')\n"
                    "        break\n"
                    "else:\n"
                    "    print('Target not present in list!')  # Runs because no break hit\n"
                )
            },
            {
                "title": "4. Critical Trap: Mutating While Iterating",
                "content": (
                    "⚠️ **Common Bug:** Removing elements from a list while iterating across it skips elements because "
                    "indices shift beneath the iterator. Instead, iterate over a slice copy `list[:]` or use a list comprehension."
                ),
                "code": (
                    "nums = [1, 2, 3, 4, 5, 6]\n"
                    "# Clean and idiomatic:\n"
                    "evens = [x for x in nums if x % 2 == 0]\n"
                )
            }
        ]
    },
    "Functions": {
        "title": "Functions, Scope & Functional Patterns",
        "topic": "Functions",
        "estimated_minutes": 25,
        "difficulty": "Intermediate",
        "summary": "Master function definitions, default parameters, positional vs keyword arguments, *args/**kwargs, variable scope (LEGB), and closures.",
        "prerequisites": "Variables and Data Types, Conditional Statements, Loops",
        "sections": [
            {
                "title": "1. Function Basics & The Default None Return",
                "content": (
                    "Functions encapsulate reusable logic. If a function lacks an explicit `return` statement, "
                    "it returns `None` automatically."
                ),
                "code": (
                    "def add(a: int, b: int) -> int:\n"
                    "    return a + b\n\n"
                    "result = add(15, 25)\n"
                    "print(result)  # 40\n"
                )
            },
            {
                "title": "2. Positional, Keyword, and Variable Arguments",
                "content": (
                    "- Default arguments allow optional parameters.\n"
                    "- `*args` packs extra positional arguments into a tuple.\n"
                    "- `**kwargs` packs extra keyword arguments into a dictionary."
                ),
                "code": (
                    "def build_profile(name, *skills, **metadata):\n"
                    "    print(f'Student: {name}')\n"
                    "    print(f'Skills tuple: {skills}')\n"
                    "    print(f'Metadata dict: {metadata}')\n\n"
                    "build_profile('Ananya', 'Python', 'ML', level='Advanced', team='NeuroForge')\n"
                )
            },
            {
                "title": "3. The LEGB Scope Rule",
                "content": (
                    "Python looks up names in this order:\n"
                    "1. **Local (L)**: inside current function\n"
                    "2. **Enclosing (E)**: outer enclosing functions (closures)\n"
                    "3. **Global (G)**: module-level names\n"
                    "4. **Built-in (B)**: Python built-ins like `len`, `range`"
                ),
                "code": (
                    "counter = 0\n"
                    "def increment():\n"
                    "    # counter += 1  # UnboundLocalError without global declaration!\n"
                    "    global counter\n"
                    "    counter += 1\n"
                )
            },
            {
                "title": "4. The Infamous Mutable Default Argument Trap",
                "content": (
                    "⚠️ **Critical Bug:** Default arguments are evaluated once when the function is defined, NOT each time it is called. "
                    "If you use a mutable default like `def add_item(x, lst=[]):`, all calls share the same list in memory!"
                ),
                "code": (
                    "# Correct, professional pattern:\n"
                    "def add_item(item, target=None):\n"
                    "    if target is None:\n"
                    "        target = []\n"
                    "    target.append(item)\n"
                    "    return target\n"
                )
            }
        ]
    },
    "Lists and Dictionaries": {
        "title": "Collections: Lists & Dictionaries Deep Dive",
        "topic": "Lists and Dictionaries",
        "estimated_minutes": 30,
        "difficulty": "Intermediate to Advanced",
        "summary": "Master lists, indexing, slicing, list comprehensions, hash maps (dictionaries), key constraints, and shallow vs deep copies.",
        "prerequisites": "Variables and Data Types, Loops, Functions",
        "sections": [
            {
                "title": "1. List Slicing & Advanced Strides",
                "content": (
                    "List slices have the syntax `collection[start:stop:step]`. "
                    "Negative indices count backward from the end (`-1` is the last element). "
                    "A negative step reverses traversal."
                ),
                "code": (
                    "nums = [10, 20, 30, 40, 50, 60]\n"
                    "print(nums[1:4])   # [20, 30, 40]\n"
                    "print(nums[::-1])  # [60, 50, 40, 30, 20, 10] (Reversed!)\n"
                    "print(nums[::2])   # [10, 30, 50] (Every second item)\n"
                )
            },
            {
                "title": "2. Dictionaries & Safe Access with .get()",
                "content": (
                    "Dictionaries are key-value mappings with $O(1)$ average lookup complexity. "
                    "Keys must be hashable and immutable (strings, numbers, tuples). "
                    "Accessing a non-existent key via `dict[key]` raises `KeyError`. Use `.get(key, default)` for graceful fallbacks."
                ),
                "code": (
                    "student = {'name': 'Dev', 'score': 94}\n"
                    "# Safe lookup without KeyError:\n"
                    "badge = student.get('badge', 'Unranked')\n"
                    "print(badge)  # 'Unranked'\n"
                )
            },
            {
                "title": "3. Comprehensions (List & Dict)",
                "content": (
                    "Comprehensions provide a concise, readable, and fast syntax for constructing new sequences."
                ),
                "code": (
                    "# List comprehension with condition\n"
                    "squares = [x**2 for x in range(10) if x % 2 == 0]\n\n"
                    "# Dictionary comprehension\n"
                    "names = ['Alice', 'Bob', 'Charlie']\n"
                    "name_lengths = {name: len(name) for name in names}\n"
                    "print(name_lengths)  # {'Alice': 5, 'Bob': 3, 'Charlie': 7}\n"
                )
            },
            {
                "title": "4. Shallow Copy vs Deep Copy",
                "content": (
                    "⚠️ **Gotcha:** `list.copy()` or `b = list(a)` performs a shallow copy. "
                    "If the list contains nested lists or dictionaries, the inner objects are still shared references! "
                    "Use `copy.deepcopy()` for independent nested structures."
                ),
                "code": (
                    "import copy\n"
                    "orig = [[1, 2], [3, 4]]\n"
                    "shallow = orig.copy()\n"
                    "deep = copy.deepcopy(orig)\n\n"
                    "orig[0][0] = 99\n"
                    "print(shallow[0][0])  # 99 (shared nested reference!)\n"
                    "print(deep[0][0])     # 1 (completely isolated copy!)\n"
                )
            }
        ]
    }
}

def get_lesson(topic: str):
    """Retrieve full educational lesson content by topic name."""
    return LESSONS.get(topic, None)
