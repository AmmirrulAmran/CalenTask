import datetime
import calendar
import os
from flask import Flask, redirect, render_template, request, url_for
from livereload import Server
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.normpath(os.path.join(BASE_DIR, '..', 'frontend'))

# 1. Create app first
app = Flask(__name__, 
            template_folder=FRONTEND_DIR,
            static_folder=os.path.join(BASE_DIR, 'static'))

# 2. Configure app
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SECRET_KEY'] = 'your-secret-key'

# 3. Create db and login_manager using the app
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    tasks = db.relationship('ToDoList', backref='user', lazy=True)

class ToDoList(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    noteContent = db.Column(db.String(200),nullable = False)
    dateCreated = db.Column(db.Date, nullable = False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)





@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if password != confirm:
            return render_template('register.html', error='Passwords do not match')

        existing = User.query.filter_by(username=username).first()
        if existing:
            return render_template('register.html', error='Username already taken')

        hashed = generate_password_hash(password)
        new_user = User(username=username, password=hashed)
        db.session.add(new_user)
        db.session.commit()
        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect('/')
        else:
            return render_template('login.html', error='Invalid username or password')
    
    return render_template('Login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/login')


@app.route('/')
@login_required 
def index():
    tasks = ToDoList.query.filter_by(user_id=current_user.id).all()
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    

    today = datetime.date.today()

    if not year or not month:
        year = today.year
        month = today.month

    cal = calendar.monthcalendar(year, month)
    month_name = datetime.date(year, month, 1).strftime('%B %Y')
    today_day = today.day if (year == today.year and month == today.month) else -1

    if month == 1:
        prev_month, prev_year = 12, year - 1
    else:
        prev_month, prev_year = month - 1, year

    if month == 12:
        next_month, next_year = 1, year + 1
    else:
        next_month, next_year = month + 1, year



    return render_template(
        "template.html",
        month=month,
        year=year,
        prevMonth=prev_month,
        prevYear=prev_year,
        nextMonth=next_month,
        nextYear=next_year,
        month_name=month_name,
        today_day=today_day,
        tasks=tasks,
        calendar=cal
    )


@app.route('/delete/<int:id>')
def delete(id):
    taskToDelete = ToDoList.query.get_or_404(id)

    try:
        db.session.delete(taskToDelete)
        db.session.commit()
        return redirect('/')
    except Exception as e:
        return str(e)
    


@app.route('/edit/<int:id>')
def edit(id):
    taskToEdit = ToDoList.query.get_or_404(id)
    
    today = datetime.date.today()
    year = request.args.get('year', type=int) or taskToEdit.dateCreated.year
    month = request.args.get('month', type=int) or taskToEdit.dateCreated.month

    cal = calendar.monthcalendar(year, month)
    month_name = datetime.date(year, month, 1).strftime('%B %Y')
    today_day = today.day if (year == today.year and month == today.month) else -1

    if month == 1:
        prev_month, prev_year = 12, year - 1
    else:
        prev_month, prev_year = month - 1, year

    if month == 12:
        next_month, next_year = 1, year + 1
    else:
        next_month, next_year = month + 1, year

    return render_template('edit.html', 
        task=taskToEdit,
        calendar=cal,
        month_name=month_name,
        today_day=today_day,
        year=year,
        month=month,
        prevMonth=prev_month,
        prevYear=prev_year,
        nextMonth=next_month,
        nextYear=next_year
    )

@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    taskToUpdate = ToDoList.query.get_or_404(id)
    try:
        taskToUpdate.noteContent = request.form.get('noteContent')
        date_str = request.form.get('dateCreated')
        taskToUpdate.dateCreated = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
        db.session.commit()
        return redirect('/')
    except Exception as e:
        return str(e)



@app.route('/add-task', methods = ['POST'])
@login_required 
def add_task():
    content = request.form.get('noteContent')
    date_str = request.form.get('dateCreated')
    print(f"content: {content}, date: {date_str}")  

    if not content or not date_str:
        print("Missing content or date!")
        return redirect(url_for('index'))  # just go back if something is missing

    date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()

    new_task = ToDoList(noteContent=content, dateCreated=date, user_id=current_user.id)
    db.session.add(new_task)
    db.session.commit()

    return redirect(url_for('index'))




with app.app_context():
    db.create_all()

if __name__ == "__main__":
    server = Server(app.wsgi_app)
    server.watch(FRONTEND_DIR)
    server.watch(os.path.join(BASE_DIR, 'app.py'))
    server.serve(port=5000, debug=True, open_url_delay=1)


#     This is the **core concept of Flask navigation**, and once you understand this, everything will click.

# ---

# # 🧠 Short answer

# When you press **Next**, it “knows” the new year because:

# > The browser sends the new year/month in the URL → Flask reads it again → recalculates everything.

# ---

# # 🔥 Step-by-step flow

# Let’s say you are currently on:

# ```plaintext id="a1"
# /?year=2026&month=12
# ```

# You click **Next**.

# ---

# ## 1. Your HTML builds the next link

# ```html id="b2"
# <a href="/?year=2027&month=1">Next</a>
# ```

# This comes from:

# ```python id="c3"
# next_year = 2027
# next_month = 1
# ```

# ---

# ## 2. Browser sends request

# When clicked:

# ```plaintext id="d4"
# GET /?year=2027&month=1
# ```

# ---

# ## 3. Flask receives it AGAIN

# Your function runs again:

# ```python id="e5"
# year = request.args.get('year')   # 2027
# month = request.args.get('month') # 1
# ```

# ---

# ## 4. Flask recomputes everything

# Now your backend does:

# ```python id="f6"
# calendar.monthcalendar(2027, 1)
# ```

# So it generates **January 2027 calendar**

# ---

# ## 5. New HTML is rendered

# Flask sends a brand new page:

# * January 2027 calendar
# * correct prev/next links
# * updated month title

# ---

# # 🧠 Important concept

# Flask does NOT “remember” you were in 2026.

# Instead:

# > Every click = new request = fresh calculation

# ---

# # 📌 Think of it like this

# ## Each click resets the page:

# ```plaintext id="g7"
# User clicks Next
#    ↓
# New URL is sent
#    ↓
# Flask runs index() again
#    ↓
# Everything is recalculated from URL values
#    ↓
# New page appears
# ```

# ---

# # 🚀 Why it feels like “state”

# Even though Flask is stateless:

# You pass the state inside the URL:

# ```plaintext id="h8"
# /?year=2027&month=1
# ```

# So the URL itself becomes the “memory”.

# ---

# # 🧠 Key insight (VERY important)

# You are NOT storing month/year in Python memory.

# You are storing it in:

# > 👉 the URL

# That’s why navigation works.

# ---

# # 🔥 Mental model to remember forever

# | Thing           | Role                     |
# | --------------- | ------------------------ |
# | HTML link       | sends new request        |
# | URL params      | carry state (year/month) |
# | Flask route     | recalculates everything  |
# | render_template | rebuilds page            |

# ---

# # 💡 Why your idea feels confusing

# You thought:

# > “How does it know it's new year?”

# But actually:

# 👉 It doesn’t “know”
# 👉 You explicitly tell it in the URL

# ---

# # If you want next level understanding

# I can show you:

# * how apps remember state WITHOUT URL (sessions)
# * how React avoids page reloads
# * how real calendar apps store data in database per month

# Just tell me 👍
