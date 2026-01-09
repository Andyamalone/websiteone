# app.py
from flask import Flask, render_template, request, redirect, url_for
from urllib.parse import quote_plus

app = Flask(__name__)

# ----------------------------
# Question generation utilities
# ----------------------------

CORE_TOPICS = {
    "anaconda": [
        "What is Anaconda primarily used for in Python development?",
        "Which tool does Anaconda provide for environment management?",
        "How do you create a new environment in Anaconda?",
    ],
    "python history": [
        "Who created Python?",
        "In which year was Python first released?",
        "What is the philosophy behind Python's design often summarized as?",
    ],
    "data types": [
        "Name three built-in data types in Python.",
        "What is the difference between list and tuple?",
        "Is string mutable or immutable in Python?",
    ],
    "type casting": [
        "What function converts a string '123' to an integer?",
        "Explain what happens when casting 3.9 to int.",
        "How do you convert a list of strings to integers safely?",
    ],
    "lists": [
        "How do you create a list of numbers from 1 to 5?",
        "What does list.append(x) do?",
        "What is the difference between append and extend?",
    ],
    "functions": [
        "What does the print() function return?",
        "How does max() behave with mixed numeric types?",
        "What does count() do on a list?",
    ],
    "indexing": [
        "What is the index of the first element in a Python list?",
        "What does my_list[-1] refer to?",
        "How do you safely access an element by index?",
    ],
    "slicing": [
        "What does my_list[1:4] return?",
        "How to slice every second element of a list?",
        "How do you copy a list using slicing?",
    ],
}

def normalize(text: str) -> str:
    return (text or "").lower()

def extract_topics(user_text: str):
    text = normalize(user_text)
    matched = []
    for key in CORE_TOPICS:
        if key in text:
            matched.append(key)
    # If none matched, infer from keywords
    keywords = {
        "anaconda": ["conda", "environment", "jupyter", "packages"],
        "python history": ["history", "guido", "pep 20", "zen"],
        "data types": ["int", "float", "str", "bool", "tuple", "list", "dict", "set"],
        "type casting": ["cast", "int()", "float()", "str()", "conversion"],
        "lists": ["list", "append", "extend", "pop"],
        "functions": ["print", "max", "count", "len", "def"],
        "indexing": ["index", "position", "[-1]", "[0]"],
        "slicing": ["slice", "[:]", "[::]", "[a:b]"],
    }
    for topic, keys in keywords.items():
        if any(k in text for k in keys) and topic not in matched:
            matched.append(topic)
    if not matched:
        matched = ["data types", "lists", "indexing", "slicing", "functions", "type casting"]
    return matched

def generate_mcqs(topics, n=20):
    base_questions = []
    for t in topics:
        for q in CORE_TOPICS.get(t, []):
            base_questions.append((t, q))
    # Add general MCQs
    general_mcqs = [
        ("python history", "Python was created by ____.", ["Guido van Rossum", "James Gosling", "Dennis Ritchie", "Bjarne Stroustrup"], 0),
        ("data types", "Which is a mutable built-in type?", ["tuple", "string", "list", "int"], 2),
        ("type casting", "What is int(3.9)?", ["3", "4", "3.9", "Error"], 0),
        ("lists", "What does list.extend([1,2]) do?", ["Adds a single item", "Concatenates elements", "Removes elements", "Sorts list"], 1),
        ("functions", "What is the output of print(type(3.0))?", ["<class 'int'>", "<class 'float'>", "<class 'double'>", "Error"], 1),
        ("indexing", "my_list[-1] refers to ____.", ["First element", "Last element", "Second element", "Error"], 1),
        ("slicing", "[1:4] returns ____ elements.", ["indices 1,2,3", "indices 1,2,3,4", "indices 0,1,2", "indices 2,3,4"], 0),
        ("anaconda", "Which tool manages packages in Anaconda?", ["pip", "conda", "npm", "apt"], 1),
    ]
    mcqs = []
    # Turn base questions into MCQ stubs with generic options
    generic_options = [
        "A concept related to the topic",
        "A built-in function",
        "A common misconception",
        "None of the above",
    ]
    for t, q in base_questions:
        mcqs.append({"topic": t, "question": q, "options": generic_options, "answer_index": 0})
    mcqs += [{"topic": t, "question": q, "options": opts, "answer_index": ans} for t, q, opts, ans in general_mcqs]
    # Expand until n
    while len(mcqs) < n:
        mcqs.append({
            "topic": "data types",
            "question": "Which of the following represents an immutable sequence?",
            "options": ["list", "tuple", "set", "dict"],
            "answer_index": 1
        })
    return mcqs[:n]

def generate_fill_in_blanks(topics, n=10):
    fibs = [
        ("functions", "The function used to display output in Python is ____.", "print"),
        ("lists", "Lists in Python are enclosed in ____ brackets.", "square"),
        ("functions", "The function max([2,5,1]) returns ____.", "5"),
        ("indexing", "Indexing in Python starts from ____.", "0"),
        ("type casting", "Converting one data type into another is called ____.", "type casting"),
        ("data types", "Strings in Python are ____ (mutable/immutable).", "immutable"),
        ("slicing", "The slice [1:4] excludes index ____.", "4"),
        ("anaconda", "Anaconda environment manager command is ____.", "conda"),
        ("python history", "Python was created by ____.", "Guido van Rossum"),
        ("data types", "A dictionary stores key-____ pairs.", "value"),
    ]
    # Repeat if needed
    out = fibs.copy()
    while len(out) < n:
        out.append(("lists", "The method that adds an element at the end is ____.", "append"))
    return out[:n]

def generate_projects(topics, n=4):
    prompts = [
        {"title": "Student marks analyzer", "desc": "Input a list of marks; print max, min, average, and count of passing marks using functions and list methods."},
        {"title": "Interactive calculator", "desc": "Implement add, subtract, multiply, divide; accept user input; handle type casting and errors gracefully."},
        {"title": "Word frequency tool", "desc": "Take a sentence, type-cast to lower case, split into words, count frequencies, and show top 5."},
        {"title": "List lab", "desc": "Demonstrate indexing and slicing on sample lists; show reversed list, middle slice, and every second element."},
        {"title": "Anaconda environment helper", "desc": "Display instructions to create environments, install packages, and export environment specs."},
    ]
    return prompts[:n]

def generate_history_questions(n=5):
    qs = [
        "Who created Python and what motivated its design?",
        "What is the significance of the Zen of Python (PEP 20)?",
        "How did Python evolve through versions 2.x to 3.x?",
        "What are key philosophies that impact readability and simplicity?",
        "Name two milestones in Python’s ecosystem (e.g., packaging, data science).",
    ]
    return qs[:n]

def generate_syntax_snippets():
    return [
        {"title": "Type casting basics", "code": "x = '123'\ny = int(x)\nprint(y + 10)  # 133"},
        {"title": "List slicing", "code": "my_list = [10, 20, 30, 40, 50]\nprint(my_list[1:4])  # [20, 30, 40]"},
        {"title": "Indexing examples", "code": "nums = [1, 2, 3]\nprint(nums[0])   # 1\nprint(nums[-1])  # 3"},
        {"title": "Functions: print, max, count", "code": "data = [3, 7, 3]\nprint(max(data))    # 7\nprint(data.count(3))  # 2"},
    ]

# ----------------------------
# Routes
# ----------------------------

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        understanding = request.form.get("understanding", "")
        num_mcq = int(request.form.get("num_mcq", "20"))
        num_fib = int(request.form.get("num_fib", "10"))
        topics = extract_topics(understanding)
        mcqs = generate_mcqs(topics, n=num_mcq)
        fibs = generate_fill_in_blanks(topics, n=num_fib)
        projects = generate_projects(topics, n=4)
        history = generate_history_questions(n=5)
        syntax = generate_syntax_snippets()
        return render_template(
            "results.html",
            understanding=understanding,
            topics=topics,
            mcqs=mcqs,
            fibs=fibs,
            projects=projects,
            history=history,
            syntax=syntax,
        )
    return render_template("index.html")

@app.route("/search", methods=["GET"])
def search():
    q = request.args.get("q", "")
    if not q:
        return redirect(url_for("index"))
    # Python official docs search redirect
    target = f"https://docs.python.org/3/search.html?q={quote_plus(q)}&check_keywords=yes&area=default"
    return redirect(target)

# About page (optional flair)
@app.route("/about")
def about():
    return render_template("base.html", custom_title="About", custom_content="Made by Anand — Python Neon Learning. Explore, learn, and glow!")


if __name__ == "__main__":
    app.run(debug=True)
