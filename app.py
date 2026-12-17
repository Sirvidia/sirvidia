from flask import Flask


app = Flask(__name__, static_folder="Frontend", static_url_path="")


@app.get("/")
def index():
    return app.send_static_file("index.html")
