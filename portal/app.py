from flask import Flask, render_template
from ipam import list_vlans
app = Flask(__name__)

@app.route("/vlans")
def vlans():
    return render_template("vlans.html", vlans=list_vlans())
