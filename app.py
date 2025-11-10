from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Database configuration (SQLite file)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Model definition
class Todo(db.Model):
    Sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"{self.Sno} - {self.title}"  # ✅ fixed small typo (was self.sno)


# Home route – add & show todos
@app.route('/', methods=['GET', 'POST'])
def hello_world():
    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['desc']
        todo = Todo(title=title, desc=desc)
        db.session.add(todo)
        db.session.commit()
        return redirect('/')  # ✅ add redirect after POST to prevent resubmission

    allTodo = Todo.query.all()
    return render_template('index.html', allTodo=allTodo)


# Optional: Just a debug/test route
@app.route('/show')
def product():
    allTodo = Todo.query.all()
    print(allTodo)
    return 'this is my product page'


# ✅ Update route (fixed logic)
@app.route("/update/<int:Sno>", methods=['GET', 'POST'])
def update(Sno):
    todo = Todo.query.filter_by(Sno=Sno).first()

    if not todo:
        return "Todo not found", 404  # ✅ safer: handle invalid ID gracefully

    if request.method == 'POST':
        todo.title = request.form['title']
        todo.desc = request.form['desc']
        db.session.commit()
        return redirect('/')

    # ✅ only one render_template line, previous duplicate removed
    return render_template('update.html', todo=todo)


# Delete route
@app.route('/delete/<int:Sno>')
def delete(Sno):
    todo = Todo.query.filter_by(Sno=Sno).first()

    if not todo:
        return "Todo not found", 404

    db.session.delete(todo)
    db.session.commit()
    return redirect("/")


# Create all tables in the correct context


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    port = int(os.environ.get("PORT", 5000))  # ✅ Render gives PORT dynamically
    app.run(host="0.0.0.0", port=port, debug=True)
