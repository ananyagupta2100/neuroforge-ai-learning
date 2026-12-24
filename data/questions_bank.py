"""
NeuroForge Question Bank
Contains 35+ diagnostic and adaptive questions across 5 core Python topics:
1. Variables and Data Types
2. Conditional Statements
3. Loops
4. Functions
5. Lists and Dictionaries

Each question includes:
- id: unique identifier
- topic: core topic
- concept: specific sub-concept / skill tag
- difficulty: 'Easy', 'Medium', 'Hard'
- question: question text (with formatted code if applicable)
- options: list of 4 choices
- correct_index: 0-indexed correct option
- explanation: comprehensive conceptual explanation
- hint: gentle guidance for adaptive practice
"""

QUESTIONS = [
    # ==========================================
    # 1. VARIABLES AND DATA TYPES
    # ==========================================
    {
        "id": "var_01",
        "topic": "Variables and Data Types",
        "concept": "Dynamic Typing & Reassignment",
        "difficulty": "Easy",
        "question": "What is the output of the following Python code?\n```python\nx = 10\nx = 'NeuroForge'\nprint(type(x))\n```",
        "options": [
            "<class 'int'>",
            "<class 'str'>",
            "TypeError: Cannot reassign variable type",
            "<class 'object'>"
        ],
        "correct_index": 1,
        "explanation": "Python is dynamically typed. Variables can reference an integer at one moment and be reassigned to reference a string (`str`) without type errors.",
        "hint": "Python variables are just names pointing to objects in memory; their type changes with reassignment."
    },
    {
        "id": "var_02",
        "topic": "Variables and Data Types",
        "concept": "Type Casting & Floor Division",
        "difficulty": "Easy",
        "question": "What is the value of `result` after executing:\n```python\na = 7\nb = 2\nresult = a // b\n```",
        "options": [
            "3.5",
            "3",
            "4",
            "3.0"
        ],
        "correct_index": 1,
        "explanation": "The `//` operator performs floor division (integer division), which rounds down to the nearest whole integer (7 // 2 = 3). Standard division `/` would produce 3.5.",
        "hint": "Double slash `//` truncates the decimal part towards negative infinity."
    },
    {
        "id": "var_03",
        "topic": "Variables and Data Types",
        "concept": "String Immutability & Methods",
        "difficulty": "Medium",
        "question": "What will be printed by this code?\n```python\ntext = 'python'\ntext.upper()\nprint(text)\n```",
        "options": [
            "PYTHON",
            "python",
            "None",
            "AttributeError: Strings have no upper method"
        ],
        "correct_index": 1,
        "explanation": "Strings in Python are immutable. The method `text.upper()` returns a new string `'PYTHON'`, but does NOT modify `text` in-place. Since the return value wasn't reassigned, `text` remains `'python'`.",
        "hint": "Strings cannot be modified in-place; methods return new strings."
    },
    {
        "id": "var_04",
        "topic": "Variables and Data Types",
        "concept": "Boolean Evaluation & Truthiness",
        "difficulty": "Medium",
        "question": "Which of the following expressions evaluates to `False` in Python?",
        "options": [
            "bool('False')",
            "bool([0])",
            "bool('')",
            "bool(-1)"
        ],
        "correct_index": 2,
        "explanation": "In Python, empty collections and empty strings `''` evaluate to falsy (False). Non-empty strings like `'False'` and lists with elements like `[0]` evaluate to True, as do non-zero integers like `-1`.",
        "hint": "Check which option represents an empty container or string."
    },
    {
        "id": "var_05",
        "topic": "Variables and Data Types",
        "concept": "Multiple Assignment & Swapping",
        "difficulty": "Medium",
        "question": "What are the values of `x` and `y` after executing:\n```python\nx, y = 5, 10\nx, y = y, x + y\n```",
        "options": [
            "x = 10, y = 15",
            "x = 10, y = 20",
            "x = 15, y = 15",
            "x = 10, y = 10"
        ],
        "correct_index": 0,
        "explanation": "In multiple assignment `x, y = y, x + y`, the expressions on the right-hand side (`y` and `x + y`) are evaluated first using the original values (10 and 5 + 10 = 15) before binding to `x` and `y`.",
        "hint": "Evaluate the entire right-hand side tuple first before updating the left-hand variables."
    },
    {
        "id": "var_06",
        "topic": "Variables and Data Types",
        "concept": "Variable Scope & Identity",
        "difficulty": "Hard",
        "question": "Consider the following code snippet:\n```python\na = [1, 2, 3]\nb = a\nc = a.copy()\nprint(a is b, a is c)\n```\nWhat is the output?",
        "options": [
            "True True",
            "True False",
            "False True",
            "False False"
        ],
        "correct_index": 1,
        "explanation": "The `is` operator checks memory identity. `b = a` creates an alias pointing to the exact same list object (`a is b` is True). `c = a.copy()` creates a new independent list with the same contents (`a is c` is False).",
        "hint": "Distinguish between assigning a reference and creating a distinct clone in memory."
    },
    {
        "id": "var_07",
        "topic": "Variables and Data Types",
        "concept": "Float Precision & Arithmetic",
        "difficulty": "Hard",
        "question": "What is the result of evaluating `0.1 + 0.2 == 0.3` in standard Python?",
        "options": [
            "True",
            "False",
            "Raises a PrecisionError",
            "Indeterminate (depends on OS only)"
        ],
        "correct_index": 1,
        "explanation": "Due to IEEE 754 floating-point representation in binary, `0.1 + 0.2` equals `0.30000000000000004`, which is not strictly equal to `0.3`. Python programmers use `math.isclose()` for float comparisons.",
        "hint": "Floating-point numbers cannot always be represented with exact decimal precision in binary."
    },

    # ==========================================
    # 2. CONDITIONAL STATEMENTS
    # ==========================================
    {
        "id": "cond_01",
        "topic": "Conditional Statements",
        "concept": "Basic if-elif-else logic",
        "difficulty": "Easy",
        "question": "What will this code print?\n```python\nscore = 75\nif score >= 90:\n    print('A')\nelif score >= 70:\n    print('B')\nelif score >= 60:\n    print('C')\nelse:\n    print('F')\n```",
        "options": [
            "A",
            "B",
            "B followed by C",
            "C"
        ],
        "correct_index": 1,
        "explanation": "Python executes the first branch whose condition evaluates to `True`. Since `score >= 70` is true (75 >= 70), `'B'` is printed, and subsequent `elif` blocks are skipped.",
        "hint": "Once a matching branch in an if-elif chain executes, the rest are ignored."
    },
    {
        "id": "cond_02",
        "topic": "Conditional Statements",
        "concept": "Short-Circuit Evaluation",
        "difficulty": "Easy",
        "question": "What happens when executing:\n```python\nx = 0\nif x != 0 and 10 / x > 1:\n    print('Valid')\nelse:\n    print('Zero or Invalid')\n```",
        "options": [
            "ZeroDivisionError is raised",
            "Prints 'Zero or Invalid'",
            "Prints 'Valid'",
            "SyntaxError"
        ],
        "correct_index": 1,
        "explanation": "Python uses short-circuit evaluation for logical `and`. Because `x != 0` is `False`, Python immediately skips evaluating `10 / x > 1`, safely avoiding `ZeroDivisionError` and printing `'Zero or Invalid'`.",
        "hint": "With `and`, if the first condition is False, the second condition is never evaluated."
    },
    {
        "id": "cond_03",
        "topic": "Conditional Statements",
        "concept": "Ternary Conditional Expression",
        "difficulty": "Medium",
        "question": "What is the value of `status` after executing:\n```python\nage = 17\nstatus = 'Adult' if age >= 18 else 'Minor'\n```",
        "options": [
            "'Adult'",
            "'Minor'",
            "SyntaxError",
            "None"
        ],
        "correct_index": 1,
        "explanation": "The ternary expression format in Python is `<value_if_true> if <condition> else <value_if_false>`. Since `age >= 18` is False, `'Minor'` is assigned to `status`.",
        "hint": "Python ternary syntax places the condition between the 'if' and 'else'."
    },
    {
        "id": "cond_04",
        "topic": "Conditional Statements",
        "concept": "Chained Comparison Operators",
        "difficulty": "Medium",
        "question": "What does the expression `1 < 3 > 2` evaluate to in Python?",
        "options": [
            "True",
            "False",
            "TypeError: Cannot chain different comparison directions",
            "1"
        ],
        "correct_index": 0,
        "explanation": "Python supports chained comparisons. `1 < 3 > 2` is equivalent to `(1 < 3) and (3 > 2)`. Both are True, so the entire expression evaluates to `True`.",
        "hint": "Python translates `a < b > c` into `(a < b) and (b > c)`."
    },
    {
        "id": "cond_05",
        "topic": "Conditional Statements",
        "concept": "Truthy and Falsy Conditions",
        "difficulty": "Medium",
        "question": "What will this code print?\n```python\nitems = []\nif items:\n    print('Has items')\nelse:\n    print('Empty list')\n```",
        "options": [
            "Has items",
            "Empty list",
            "IndexError",
            "None"
        ],
        "correct_index": 1,
        "explanation": "An empty list `[]` evaluates to `False` in a boolean context. Therefore, the `else` branch is executed, printing `'Empty list'`.",
        "hint": "An empty container in Python is inherently falsy."
    },
    {
        "id": "cond_06",
        "topic": "Conditional Statements",
        "concept": "Precedence of Logical Operators",
        "difficulty": "Hard",
        "question": "What is the output of the following statement?\n```python\nprint(True or False and False)\n```",
        "options": [
            "False",
            "True",
            "SyntaxError",
            "None"
        ],
        "correct_index": 1,
        "explanation": "`and` has higher precedence than `or`. The expression is evaluated as `True or (False and False)`. Since `False and False` is `False`, `True or False` evaluates to `True`.",
        "hint": "Operator precedence: `not` > `and` > `or`."
    },
    {
        "id": "cond_07",
        "topic": "Conditional Statements",
        "concept": "Nested Conditions & Scope",
        "difficulty": "Hard",
        "question": "What is the final value of `count`?\n```python\nx, y, z = 5, 10, 15\ncount = 0\nif x < y:\n    count += 1\n    if y > z:\n        count += 2\n    elif x + y == z:\n        count += 3\nelse:\n    count += 4\n```",
        "options": [
            "1",
            "4",
            "6",
            "0"
        ],
        "correct_index": 1,
        "explanation": "1) `x < y` (5 < 10) is True, so `count` becomes 1. 2) Nested check: `y > z` (10 > 15) is False. 3) `elif x + y == z` (5 + 10 == 15) is True, so `count += 3` runs. 1 + 3 = 4.",
        "hint": "Trace each branch carefully: outer condition matches, then test the inner elif."
    },

    # ==========================================
    # 3. LOOPS
    # ==========================================
    {
        "id": "loop_01",
        "topic": "Loops",
        "concept": "range() Function & Stepping",
        "difficulty": "Easy",
        "question": "How many times does the following loop print `'NeuroForge'`?\n```python\nfor i in range(2, 8, 2):\n    print('NeuroForge')\n```",
        "options": [
            "3 times",
            "4 times",
            "6 times",
            "2 times"
        ],
        "correct_index": 0,
        "explanation": "`range(start=2, stop=8, step=2)` yields the values `2, 4, 6`. The stop value 8 is exclusive. Hence, the loop runs exactly 3 times.",
        "hint": "`range(2, 8, 2)` produces integers starting at 2, jumping by 2, stopping strictly before 8."
    },
    {
        "id": "loop_02",
        "topic": "Loops",
        "concept": "break Statement",
        "difficulty": "Easy",
        "question": "What will this code print?\n```python\ntotal = 0\nfor num in [1, 2, 3, 4, 5]:\n    if num == 3:\n        break\n    total += num\nprint(total)\n```",
        "options": [
            "3",
            "6",
            "15",
            "0"
        ],
        "correct_index": 0,
        "explanation": "When `num` is 1, `total` becomes 1. When `num` is 2, `total` becomes 3. When `num` is 3, the `break` statement immediately terminates the loop. The final value printed is 3.",
        "hint": "`break` exits the entire loop immediately without finishing current or future iterations."
    },
    {
        "id": "loop_03",
        "topic": "Loops",
        "concept": "continue Statement",
        "difficulty": "Medium",
        "question": "What is the output of the following code?\n```python\noutput = []\nfor i in range(5):\n    if i % 2 == 0:\n        continue\n    output.append(i)\nprint(output)\n```",
        "options": [
            "[0, 2, 4]",
            "[1, 3]",
            "[0, 1, 2, 3, 4]",
            "[1, 3, 5]"
        ],
        "correct_index": 1,
        "explanation": "`range(5)` generates 0, 1, 2, 3, 4. For even numbers (0, 2, 4), `continue` skips the rest of the loop iteration. Only odd numbers (1, 3) are appended.",
        "hint": "`continue` skips the remainder of the current loop iteration and moves to the next."
    },
    {
        "id": "loop_04",
        "topic": "Loops",
        "concept": "for-else Construct",
        "difficulty": "Medium",
        "question": "What will be printed by this code?\n```python\nfor n in range(3):\n    if n == 5:\n        break\nelse:\n    print('Loop completed cleanly')\n```",
        "options": [
            "Nothing",
            "Loop completed cleanly",
            "SyntaxError: else cannot be attached to for",
            "5"
        ],
        "correct_index": 1,
        "explanation": "In Python, a loop's `else` clause executes only if the loop terminates normally (without hitting a `break`). Since `n == 5` is never satisfied, the loop runs through 0, 1, 2 and triggers `'Loop completed cleanly'`.",
        "hint": "A loop `else` runs when the loop finishes naturally without encountering `break`."
    },
    {
        "id": "loop_05",
        "topic": "Loops",
        "concept": "While Loop State & Off-by-one",
        "difficulty": "Medium",
        "question": "What is the final value of `i` after this while loop?\n```python\ni = 1\nwhile i < 16:\n    i *= 2\nprint(i)\n```",
        "options": [
            "8",
            "16",
            "32",
            "Infinite Loop"
        ],
        "correct_index": 1,
        "explanation": "Iterations: i starts at 1. Iteration 1: i=2. Iteration 2: i=4. Iteration 3: i=8. Since 8 < 16 is True, Iteration 4: i=16. Now 16 < 16 is False, loop exits with i = 16.",
        "hint": "Check the value when the loop condition `i < 16` becomes False."
    },
    {
        "id": "loop_06",
        "topic": "Loops",
        "concept": "Nested Loop Accumulation",
        "difficulty": "Hard",
        "question": "What is the output of the following nested loop?\n```python\nmatrix = [[1, 2], [3, 4]]\nsum_val = 0\nfor row in matrix:\n    for val in row:\n        if val % 2 == 1:\n            sum_val += val * 2\nprint(sum_val)\n```",
        "options": [
            "8",
            "10",
            "20",
            "6"
        ],
        "correct_index": 0,
        "explanation": "The elements of matrix are 1, 2, 3, 4. Odd elements are 1 and 3. For 1: sum_val += 1*2 = 2. For 3: sum_val += 3*2 = 6. Total sum = 2 + 6 = 8.",
        "hint": "Identify which items in the 2D list meet `val % 2 == 1` and trace their multiplied sums."
    },
    {
        "id": "loop_07",
        "topic": "Loops",
        "concept": "Modifying Collections During Iteration",
        "difficulty": "Hard",
        "question": "What is dangerous or unexpected about the following code?\n```python\nnumbers = [1, 2, 3, 4, 5]\nfor x in numbers:\n    if x % 2 == 0:\n        numbers.remove(x)\n```",
        "options": [
            "It raises a CompilationError",
            "Items are skipped because mutating the list shifts remaining indices during iteration",
            "Python automatically rolls back list mutations inside for loops",
            "It always empties the list"
        ],
        "correct_index": 1,
        "explanation": "Modifying a list (adding or removing items) while iterating over it shifts the internal index pointer, causing Python to skip elements. A list comprehension or iterating over a copy (`numbers[:]`) should be used instead.",
        "hint": "Never remove elements from a list while iterating directly across it."
    },

    # ==========================================
    # 4. FUNCTIONS
    # ==========================================
    {
        "id": "func_01",
        "topic": "Functions",
        "concept": "Return vs Print",
        "difficulty": "Easy",
        "question": "What is stored in variable `ans`?\n```python\ndef greet(name):\n    print('Hello ' + name)\n\nans = greet('Student')\n```",
        "options": [
            "'Hello Student'",
            "None",
            "'' (empty string)",
            "TypeError"
        ],
        "correct_index": 1,
        "explanation": "A Python function that does not include an explicit `return` statement automatically returns `None`. Printing output to the console is not the same as returning a value.",
        "hint": "If a function doesn't have a `return` keyword, what does it return by default?"
    },
    {
        "id": "func_02",
        "topic": "Functions",
        "concept": "Positional and Keyword Arguments",
        "difficulty": "Easy",
        "question": "What is the output of calling this function?\n```python\ndef compute(a, b=5, c=10):\n    return a + b - c\n\nprint(compute(20, c=5))\n```",
        "options": [
            "20",
            "15",
            "25",
            "TypeError: missing argument"
        ],
        "correct_index": 0,
        "explanation": "The call passes positional argument `a=20`. `b` retains its default value of 5. Keyword argument `c` is overridden with 5. So `20 + 5 - 5 = 20`.",
        "hint": "Any unspecified parameter with a default value keeps its default."
    },
    {
        "id": "func_03",
        "topic": "Functions",
        "concept": "Variable Scope (LEGB Rule)",
        "difficulty": "Medium",
        "question": "What does this code print?\n```python\nx = 50\ndef modify():\n    x = 10\n    return x\n\nmodify()\nprint(x)\n```",
        "options": [
            "10",
            "50",
            "UnboundLocalError",
            "None"
        ],
        "correct_index": 1,
        "explanation": "`x = 10` creates a local variable inside the function `modify()`. It does not alter the global variable `x = 50`. Thus, printing `x` outside prints 50.",
        "hint": "Assigning to a variable inside a function without the `global` keyword creates a local variable."
    },
    {
        "id": "func_04",
        "topic": "Functions",
        "concept": "*args and **kwargs Packing",
        "difficulty": "Medium",
        "question": "What is the type of `args` and `kwargs` inside the function?\n```python\ndef demo(*args, **kwargs):\n    pass\n```",
        "options": [
            "list and dict",
            "tuple and dict",
            "tuple and list",
            "list and list"
        ],
        "correct_index": 1,
        "explanation": "`*args` packs arbitrary positional arguments into an immutable `tuple`. `**kwargs` packs arbitrary keyword arguments into a `dict`.",
        "hint": "*packs into a tuple, **packs into a dictionary."
    },
    {
        "id": "func_05",
        "topic": "Functions",
        "concept": "Lambda Functions",
        "difficulty": "Medium",
        "question": "What does the following snippet output?\n```python\nmultiplier = lambda x, factor=2: x * factor\nprint(multiplier(4, 3))\n```",
        "options": [
            "8",
            "12",
            "4",
            "TypeError"
        ],
        "correct_index": 1,
        "explanation": "The lambda takes two parameters `x` and `factor` (default 2). In `multiplier(4, 3)`, `x` is 4 and `factor` is explicitly passed as 3, producing `4 * 3 = 12`.",
        "hint": "Explicit arguments override default arguments in lambda functions."
    },
    {
        "id": "func_06",
        "topic": "Functions",
        "concept": "Mutable Default Arguments Trap",
        "difficulty": "Hard",
        "question": "What is printed by the following code?\n```python\ndef append_val(val, target_list=[]):\n    target_list.append(val)\n    return target_list\n\nprint(append_val(1))\nprint(append_val(2))\n```",
        "options": [
            "[1] then [2]",
            "[1] then [1, 2]",
            "[1] then []",
            "TypeError: mutable default arguments forbidden"
        ],
        "correct_index": 1,
        "explanation": "Default argument expressions are evaluated once when the function definition is executed, NOT on each call. Both calls share the exact same list instance in memory, resulting in `[1]` then `[1, 2]`. Idiomatic Python uses `target_list=None`.",
        "hint": "In Python, default arguments are evaluated only once at function definition time."
    },
    {
        "id": "func_07",
        "topic": "Functions",
        "concept": "Closures and Enclosing Scope",
        "difficulty": "Hard",
        "question": "What will be printed when running:\n```python\ndef make_adder(n):\n    def adder(x):\n        return x + n\n    return adder\n\nadd5 = make_adder(5)\nprint(add5(10))\n```",
        "options": [
            "15",
            "5",
            "10",
            "TypeError: 'function' object is not callable"
        ],
        "correct_index": 0,
        "explanation": "This demonstrates a closure. The inner function `adder` retains access to the variable `n` from the enclosing scope of `make_adder`. When `add5(10)` is invoked, `x=10` and `n=5`, yielding 15.",
        "hint": "Inner functions remember variables from their outer enclosing scope."
    },

    # ==========================================
    # 5. LISTS AND DICTIONARIES
    # ==========================================
    {
        "id": "coll_01",
        "topic": "Lists and Dictionaries",
        "concept": "List Slicing Syntax",
        "difficulty": "Easy",
        "question": "What is the result of `colors[1:4]` given:\n```python\ncolors = ['red', 'green', 'blue', 'yellow', 'purple']\n```",
        "options": [
            "['red', 'green', 'blue']",
            "['green', 'blue', 'yellow']",
            "['green', 'blue', 'yellow', 'purple']",
            "['blue', 'yellow', 'purple']"
        ],
        "correct_index": 1,
        "explanation": "List slicing `[start:stop]` includes index `start` (index 1 is `'green'`) and excludes index `stop` (index 4 is `'purple'`). So indices 1, 2, and 3 are taken: `['green', 'blue', 'yellow']`.",
        "hint": "Slicing is zero-indexed and exclusive of the end index."
    },
    {
        "id": "coll_02",
        "topic": "Lists and Dictionaries",
        "concept": "Dictionary .get() vs [] Access",
        "difficulty": "Easy",
        "question": "What happens when executing:\n```python\nstudent = {'name': 'Sam', 'score': 92}\nprint(student.get('grade', 'N/A'))\n```",
        "options": [
            "KeyError: 'grade'",
            "'N/A'",
            "None",
            "False"
        ],
        "correct_index": 1,
        "explanation": "The `.get(key, default)` method returns the specified fallback value (here `'N/A'`) if the key is not found in the dictionary, avoiding a `KeyError`.",
        "hint": "The `.get()` method takes an optional second argument as a fallback value."
    },
    {
        "id": "coll_03",
        "topic": "Lists and Dictionaries",
        "concept": "List Comprehensions with Filters",
        "difficulty": "Medium",
        "question": "What is the content of `evens`?\n```python\nnumbers = [1, 2, 3, 4, 5, 6]\nevens = [x * 2 for x in numbers if x % 2 == 0]\n```",
        "options": [
            "[2, 4, 6]",
            "[4, 8, 12]",
            "[2, 4, 6, 8, 10, 12]",
            "[4, 16, 36]"
        ],
        "correct_index": 1,
        "explanation": "The filter `if x % 2 == 0` selects even numbers from `numbers`: 2, 4, 6. Then `x * 2` multiplies each selected number by 2, yielding `[4, 8, 12]`.",
        "hint": "First filter the matching items, then apply the transformation expression."
    },
    {
        "id": "coll_04",
        "topic": "Lists and Dictionaries",
        "concept": "Dictionary Key Types & Immutability",
        "difficulty": "Medium",
        "question": "Which of the following data structures CANNOT be used as a key in a Python dictionary?",
        "options": [
            "(1, 2, 3) (tuple)",
            "'id' (string)",
            "[1, 2, 3] (list)",
            "42 (integer)"
        ],
        "correct_index": 2,
        "explanation": "Dictionary keys must be hashable and immutable. Lists are mutable and cannot be hashed, so attempting to use a list as a dictionary key raises `TypeError: unhashable type: 'list'`.",
        "hint": "Dictionary keys must be immutable and hashable."
    },
    {
        "id": "coll_05",
        "topic": "Lists and Dictionaries",
        "concept": "Dictionary Comprehensions",
        "difficulty": "Medium",
        "question": "What is the output of the following dictionary comprehension?\n```python\nwords = ['ai', 'code', 'data']\nd = {w: len(w) for w in words if len(w) > 2}\nprint(d)\n```",
        "options": [
            "{'code': 4, 'data': 4}",
            "{'ai': 2, 'code': 4, 'data': 4}",
            "{'code': 4}",
            "['code', 'data']"
        ],
        "correct_index": 0,
        "explanation": "The condition `len(w) > 2` excludes `'ai'` because its length is 2 (not strictly greater than 2). Both `'code'` (4) and `'data'` (4) satisfy the condition.",
        "hint": "Check the strict inequality `> 2` against `'ai'`."
    },
    {
        "id": "coll_06",
        "topic": "Lists and Dictionaries",
        "concept": "List Slicing with Negative Step (Reverse)",
        "difficulty": "Hard",
        "question": "What does the expression `nums[::-2]` return for `nums = [10, 20, 30, 40, 50]`?",
        "options": [
            "[50, 40, 30]",
            "[50, 30, 10]",
            "[10, 30, 50]",
            "[40, 20]"
        ],
        "correct_index": 1,
        "explanation": "A slice step of `-2` traverses the list backwards starting from the last item (50), taking every second element: index 4 (50), index 2 (30), index 0 (10). Result: `[50, 30, 10]`.",
        "hint": "A negative step moves backwards from the end of the list."
    },
    {
        "id": "coll_07",
        "topic": "Lists and Dictionaries",
        "concept": "Shallow vs Deep Copy in Nested Collections",
        "difficulty": "Hard",
        "question": "What is printed by the following code?\n```python\na = [[1, 2], [3, 4]]\nb = list(a)\nb[0].append(99)\nprint(a[0])\n```",
        "options": [
            "[1, 2]",
            "[1, 2, 99]",
            "[[1, 2, 99], [3, 4]]",
            "IndexError"
        ],
        "correct_index": 1,
        "explanation": "`list(a)` creates a shallow copy. The outer list is new, but the inner nested lists are still shared references. Modifying `b[0]` modifies the exact same nested list referenced by `a[0]`, printing `[1, 2, 99]`.",
        "hint": "Shallow copies do not duplicate nested mutable objects inside containers."
    }
]

TOPICS_LIST = [
    "Variables and Data Types",
    "Conditional Statements",
    "Loops",
    "Functions",
    "Lists and Dictionaries"
]

TOPIC_PREREQUISITES = {
    "Variables and Data Types": [],
    "Conditional Statements": ["Variables and Data Types"],
    "Loops": ["Variables and Data Types", "Conditional Statements"],
    "Functions": ["Variables and Data Types", "Conditional Statements", "Loops"],
    "Lists and Dictionaries": ["Variables and Data Types", "Loops", "Functions"]
}

def get_questions_by_topic(topic: str):
    """Retrieve all questions for a given topic."""
    return [q for q in QUESTIONS if q["topic"] == topic]

def get_diagnostic_questions(num_per_topic: int = 5):
    """
    Select balanced diagnostic assessment questions (default 5 per topic = 25 questions).
    Mixes Easy, Medium, and Hard questions for each topic.
    """
    selected = []
    for topic in TOPICS_LIST:
        topic_qs = get_questions_by_topic(topic)
        # Select first num_per_topic questions
        selected.extend(topic_qs[:num_per_topic])
    return selected
