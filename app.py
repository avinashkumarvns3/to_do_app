from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
db = SQLAlchemy(app)

# Model
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    done = db.Column(db.Boolean, default=False)   # ✅ Correct line
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

# create tables if not exist (safe to run on startup)
with app.app_context():
    db.create_all()


# Home page
@app.route("/")
def index():
    tasks = Task.query.filter_by(done=False).all()
    completed = Task.query.filter_by(done=True).all()
    today = datetime.now().strftime("%A, %d %B %Y")
    return render_template("index.html", tasks=tasks, completed=completed, today=today)

# Add Task
@app.route("/add", methods=["POST"])
def add():
    task_text = request.form["task"]
    desc = request.form.get("description")
    new_task = Task(task=task_text, description=desc)
    db.session.add(new_task)
    db.session.commit()
    return redirect(url_for("index"))

# Edit Task
@app.route("/edit/<int:id>", methods=["POST"])
def edit(id):
    task = Task.query.get_or_404(id)
    task.task = request.form["task"]
    task.description = request.form.get("description")
    db.session.commit()
    return redirect(url_for("index"))

# Mark Complete
@app.route("/complete/<int:id>")
def complete(id):
    task = Task.query.get_or_404(id)
    task.done = True
    task.completed_at = datetime.utcnow()
    db.session.commit()
    return redirect(url_for("index"))

# Delete Task
@app.route("/delete/<int:id>")
def delete(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("index"))

# Daily Report
@app.route("/report")
def report():
    tasks = Task.query.all()
    completed = Task.query.filter_by(done=True).all()
    pending = Task.query.filter_by(done=False).all()

    total = len(tasks)
    done_count = len(completed)
    pending_count = len(pending)
    productivity = (done_count / total * 100) if total > 0 else 0

    today = datetime.now().strftime("%A, %d %B %Y - %I:%M %p")

    return render_template("report.html",
                           total=total,
                           done_count=done_count,
                           pending_count=pending_count,
                           productivity=productivity,
                           completed=completed,
                           pending=pending,
                           today=today)

	import os

	# DB config: use Railway/Postgres if set, otherwise local sqlite for dev
	DATABASE_URL = os.environ.get("DATABASE_URL")
	if DATABASE_URL:
        # SQLAlchemy expects postgresql:// not postgres:// for some drivers
    	DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    	app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
	else:
    	app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'

	app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
