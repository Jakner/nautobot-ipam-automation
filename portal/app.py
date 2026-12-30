import requests
from flask import Flask, render_template, request
from ipam import (list_vlans, list_prefixes, normalize_vlan_name,
find_or_create_vlan, find_or_create_prefix, find_or_create_gateway, check_request)
app = Flask(__name__)

@app.route("/vlans")
def vlans():
    return render_template("vlans.html", vlans=list_vlans())

@app.route("/prefixes")
def prefixes():
    return render_template("prefixes.html", prefixes=list_prefixes())


@app.route("/request", methods=["GET", "POST"])
def new_network():
    result = error = None
    if request.method == "POST":
        key = request.form["key"].strip()
        vlan_name = normalize_vlan_name(request.form["vlan_name"])
        if not key or not vlan_name:
            error = "Fill in both fields"
        else:
            try:
                check_request(key, vlan_name)
                vlan = find_or_create_vlan(vlan_name, key)
                prefix = find_or_create_prefix(key, vlan["id"])
                gateway = find_or_create_gateway(prefix["id"])
                result = {"vlan": vlan, "prefix": prefix, "gateway": gateway}
            except (ValueError, RuntimeError, requests.RequestException) as e:
                error = str(e)
    return render_template("request.html", result=result, error=error)
