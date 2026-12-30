from flask import Flask, render_template
from ipam import list_vlans
from ipam import list_prefixes
app = Flask(__name__)

@app.route("/vlans")
def vlans():
    return render_template("vlans.html", vlans=list_vlans())

@app.route("/prefixes")
def prefixes():
    return render_template("prefixes.html", prefixes=list_prefixes())
