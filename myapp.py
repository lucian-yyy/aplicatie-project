from flask import Flask, render_template_string, request, redirect
from datetime import datetime

app = Flask(__name__)

tasks = []

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>To-Do List</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            background-image: url('/static/background.png');
            background-size: cover;
            background-position: center;
            min-height: 100vh;
            margin: 0;
            padding: 40px;
        }

        .container {
            max-width: 750px;
            margin: auto;
            background: rgba(255, 255, 255, 0.88);
            backdrop-filter: blur(8px);
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.25);
        }

        h1 {
            text-align: center;
            color: #0077aa;
            margin-bottom: 25px;
        }

        form {
            display: grid;
            grid-template-columns: 2fr 1fr 1fr auto;
            gap: 10px;
            margin-bottom: 20px;
        }

        input, select, button {
            padding: 12px;
            border-radius: 10px;
            border: 1px solid #aacfe0;
            font-size: 14px;
        }

        button {
            background: #00a8e8;
            color: white;
            border: none;
            font-weight: bold;
            cursor: pointer;
        }

        button:hover {
            background: #0077aa;
        }

        .progress-container {
            background: #d9eef7;
            border-radius: 20px;
            overflow: hidden;
            margin-bottom: 20px;
        }

        .progress-bar {
            background: linear-gradient(90deg, #00a8e8, #00c2a8);
            color: white;
            text-align: center;
            padding: 8px;
            width: {{ progress }}%;
            font-weight: bold;
            transition: 0.3s;
        }

        .sort-links {
            text-align: center;
            margin-bottom: 20px;
        }

        .sort-links a {
            color: #0077aa;
            margin: 0 10px;
            font-weight: bold;
            text-decoration: none;
        }

        .task {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(255,255,255,0.9);
            margin-top: 12px;
            padding: 15px;
            border-radius: 14px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.08);
        }

        .done {
            text-decoration: line-through;
            color: gray;
        }

        .priority-high {
            border-left: 7px solid #ff4d4d;
        }

        .priority-medium {
            border-left: 7px solid #ffb84d;
        }

        .priority-low {
            border-left: 7px solid #4caf50;
        }

        .task-title {
            font-size: 17px;
            font-weight: bold;
        }

        .task-info {
            font-size: 13px;
            color: #555;
            margin-top: 5px;
        }

        .actions a {
            text-decoration: none;
            margin-left: 10px;
            color: white;
            background: #00a8e8;
            padding: 7px 10px;
            border-radius: 8px;
            font-size: 13px;
        }

        .actions a.delete {
            background: #ff4d4d;
        }

        .actions a:hover {
            opacity: 0.8;
        }

        @media (max-width: 700px) {

            form {
                grid-template-columns: 1fr;
            }

            .task {
                flex-direction: column;
                align-items: flex-start;
                gap: 10px;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>My To-Do List</h1>

    <div class="progress-container">
        <div class="progress-bar">
            {{ progress }}%
        </div>
    </div>

    <form method="POST" action="/add">

        <input
            type="text"
            name="title"
            placeholder="Enter task"
            required
        >

        <input
            type="date"
            name="due_date"
            required
        >

        <select name="priority">
            <option value="High">High</option>
            <option value="Medium" selected>Medium</option>
            <option value="Low">Low</option>
        </select>

        <button type="submit">
            Add
        </button>

    </form>

    <div class="sort-links">
        Sort by:
        <a href="/?sort=priority">Priority</a>
        <a href="/?sort=date">Closest Date</a>
    </div>

    {% for task in tasks %}

        <div class="task priority-{{ task.priority.lower() }}">

            <div>

                <div class="task-title {% if task.done %}done{% endif %}">
                    {{ task.title }}
                </div>

                <div class="task-info">
                    Priority: {{ task.priority }}
                    |
                    Due: {{ task.due_date }}
                </div>

            </div>

            <div class="actions">

                {% if not task.done %}
                    <a href="/done/{{ task.id }}">
                        Done
                    </a>
                {% endif %}

                <a
                    class="delete"
                    href="/delete/{{ task.id }}"
                >
                    Delete
                </a>

            </div>

        </div>

    {% endfor %}

</div>

</body>
</html>
"""


class Task:

    def __init__(
        self,
        task_id,
        title,
        due_date,
        priority,
        done=False
    ):

        self.id = task_id
        self.title = title
        self.due_date = due_date
        self.priority = priority
        self.done = done


def get_next_id():

    if not tasks:
        return 1

    return max(task.id for task in tasks) + 1


def calculate_progress():

    if not tasks:
        return 0

    done_tasks = 0

    for task in tasks:

        if task.done:
            done_tasks += 1

    return int((done_tasks / len(tasks)) * 100)


@app.route("/")
def home():

    sort_type = request.args.get("sort")

    sorted_tasks = tasks.copy()

    if sort_type == "priority":

        priority_order = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        sorted_tasks.sort(
            key=lambda task: priority_order[task.priority]
        )

    elif sort_type == "date":

        sorted_tasks.sort(
            key=lambda task:
            datetime.strptime(
                task.due_date,
                "%Y-%m-%d"
            )
        )

    progress = calculate_progress()

    return render_template_string(
        HTML,
        tasks=sorted_tasks,
        progress=progress
    )


@app.route("/add", methods=["POST"])
def add_task():

    title = request.form.get("title")
    due_date = request.form.get("due_date")
    priority = request.form.get("priority")

    new_task = Task(
        task_id=get_next_id(),
        title=title,
        due_date=due_date,
        priority=priority,
        done=False
    )

    tasks.append(new_task)

    return redirect("/")


@app.route("/done/<int:task_id>")
def mark_done(task_id):

    for task in tasks:

        if task.id == task_id:
            task.done = True
            break

    return redirect("/")


@app.route("/delete/<int:task_id>")
def delete_task(task_id):

    global tasks

    tasks = [
        task for task in tasks
        if task.id != task_id
    ]

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)