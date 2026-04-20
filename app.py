from flask import Flask, render_template, redirect, url_for, request
from models import db, Task
from forms import TaskForm
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['UPLOAD_FOLDER'] = 'uploads'

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/add', methods=['GET', 'POST'])
def add_task():
    form = TaskForm()
    if form.validate_on_submit():
        file = request.files['file']
        filename = file.filename
        if filename:
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        task = Task(title=form.title.data, description=form.description.data, filename=filename)
        db.session.add(task)
        db.session.commit()
        return redirect(url_for('view_tasks'))
    return render_template('add_task.html', form=form)

@app.route('/tasks')
def view_tasks():
    tasks = Task.query.all()
    return render_template('view_tasks.html', tasks=tasks)

@app.route('/delete/<int:id>')
def delete_task(id):
    task = Task.query.get(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('view_tasks'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_task(id):
    task = Task.query.get(id)
    form = TaskForm(obj=task)
    if form.validate_on_submit():
        task.title = form.title.data
        task.description = form.description.data
        db.session.commit()
        return redirect(url_for('view_tasks'))
    return render_template('edit_task.html', form=form)

if __name__ == '__main__':
    app.run(debug=True)