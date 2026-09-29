from datetime import datetime
from flask import Flask, flash,render_template,url_for,request,redirect,session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
import os

current_date = datetime.now().date()
app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)    

@app.route("/")
def index():
    return redirect(url_for("home"))

@app.route("/homepage")
def home():
    return render_template("home.html")

@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            # Save the logged-in user's ID
            session["user_id"] = user.id
       

            # Go to dashboard
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password")
            return redirect(url_for("login"))

    return render_template("login.html")

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        user = User(
            username=username,
            password=hashed_password
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("home"))

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    # Get today's date
    today = datetime.now().date()

    # All tasks of the logged-in user
    todos = table.query.filter_by(
        user_id=user.id
    ).all()

    # Only today's tasks
    today_todos = table.query.filter_by(
        user_id=user.id,
        due_date=today
    ).all()

    # Completed tasks
    completed_todos = table.query.filter_by(
        user_id=user.id,
        complete=True
    ).all()

    # Statistics
    completed_tasks = table.query.filter_by(
        user_id=user.id,
        complete=True
    ).count()

    remaining_tasks = table.query.filter_by(
        user_id=user.id,
        complete=False
    ).count()

    hour = datetime.now().hour

    if hour < 12:
        greeting = "Good morning"
    elif hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    return render_template(
        "dashboard.html",
        todos=todos,
        today_todos=today_todos,
        completed_todos=completed_todos,
        user=user,
        greeting=greeting,
        completed_tasks=completed_tasks,
        remaining_tasks=remaining_tasks
    )

@app.route("/complete/<int:sno>", methods=["POST"])
def complete(sno):

    if "user_id" not in session:
        return redirect(url_for("login"))

    todo = table.query.filter_by(
        sno=sno,
        user_id=session["user_id"]
    ).first()

    if todo:
        todo.complete = not todo.complete
        db.session.commit()

    return redirect(request.referrer or url_for("dashboard"))

class table(db.Model):
    user_id = db.Column(db.Integer, nullable=False)
    sno = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    due_date=db.Column(db.Date, nullable=True)
    priority=db.Column(db.String(10))
    complete=db.Column(db.Boolean, default=False)
    
@app.route("/data", methods=["POST", "GET"])
def data():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        task = request.form["task"]
        description = request.form["description"]
        due_date = request.form["due_date"]
        due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        priority=request.form["priority"]

        tasks = table(
            user_id=session["user_id"],
            task=task,
            description=description,
            due_date=due_date,
            priority=priority
        )
        

        db.session.add(tasks)
        db.session.commit()

        return redirect(url_for("dashboard"))

    return render_template("data.html")

print(current_date)

@app.route("/all_tasks/<int:user_id>")
def all_tasks(user_id):

    todos = table.query.filter_by(user_id=user_id).all()

    return render_template("tasks.html", todos=todos)




@app.route('/update/<int:user_id>/<int:sno>', methods=["GET", "POST"])
def update(user_id,sno):
    if request.method == "POST":
        task=request.form["task"]
        description=request.form["description"]
        due_date = request.form["due_date"]
        due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        priority=request.form["priority"]
        todos = table.query.filter_by(user_id=user_id, sno=sno).first()
       
        todos.task=task
        todos.description=description
        todos.due_date=due_date
        todos.priority=priority
        db.session.add(todos)
        db.session.commit()
        return redirect("/dashboard")
    todos = table.query.filter_by(user_id=user_id, sno=sno).first()
    return render_template("update.html", todos=todos)

@app.route('/delete/<int:user_id>/<int:sno>')
def delete(user_id,sno):
    todos = table.query.filter_by(user_id=user_id, sno=sno).first()

    if todos:
        db.session.delete(todos)
        db.session.commit()

    return redirect("/dashboard")

if __name__=="__main__":
    app.run(debug=True,port=3690)