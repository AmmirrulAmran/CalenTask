import datetime
import calendar
from flask import Flask, render_template, request

app = Flask(__name__,  template_folder='../frontend')
@app.route('/')
def index():
    

    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)

    today = datetime.date.today()

    if not year or not month:
        year = today.year
        month = today.month


    cal = calendar.month(year,month)

    # PREVIOUS MONTH
    if month == 1:
        prev_month = 12
        prev_year = year - 1
    else:
        prev_month = month - 1
        prev_year = year

    # NEXT MONTH
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    tasks = [
        {
            "task": "Finish project proposal",
            "date": "20/10/2026"
        },
        {
            "task": "Doctor appointment",
            "date": "22/10/2026"
        }
    ]


    print(calendar)

    return render_template(
        "template.html",
        month=month,
        year=year,
        prev_month=prev_month,
        prev_year=prev_year,
        next_month=next_month,
        next_year=next_year,
        tasks=tasks,
        calendar = cal
    )
    

    

if __name__ == "__main__":
    # shows errors in our web
    
    
    app.run(debug=True)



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
