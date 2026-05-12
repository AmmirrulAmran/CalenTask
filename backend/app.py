from flask import Flask
app = Flask(__name__)
@app.route('/')
def test():
    return "<p>Hello</p>"


if __name__ == "__main__":
    #shows errors in our web
    app.run(debug=True)