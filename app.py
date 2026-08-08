
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "vendor-demo-secret"
DB = "vendors.db"

FIELDS = [
    "vendor_name","alias","ledger_nature","class_group","address","city","district","state",
    "pin_code","gstin","gst_date","pan","aadhaar","legal_name","dealer_type",
    "contact_person","mobile","phone","email"
]

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS vendors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor_name TEXT NOT NULL UNIQUE,
        alias TEXT,
        ledger_nature TEXT,
        class_group TEXT,
        address TEXT,
        city TEXT,
        district TEXT,
        state TEXT,
        pin_code TEXT,
        gstin TEXT,
        gst_date TEXT,
        pan TEXT,
        aadhaar TEXT,
        legal_name TEXT,
        dealer_type TEXT,
        contact_person TEXT,
        mobile TEXT,
        phone TEXT,
        email TEXT,
        status TEXT DEFAULT 'Active',
        created_on TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def index():
    conn=get_db()
    vendors=conn.execute("SELECT * FROM vendors ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", vendors=vendors)

@app.post("/vendors")
def add_vendor():
    data={f:request.form.get(f,"").strip() for f in FIELDS}
    required=["vendor_name","address","state","gstin","mobile"]
    if any(not data[x] for x in required):
        flash("Please fill Vendor Name, Address, State, GSTIN and Mobile No.")
        return redirect(url_for("index")+"#form")
    if not data["pin_code"].isdigit() or len(data["pin_code"]) != 6:
        flash("PIN Code must contain 6 digits.")
        return redirect(url_for("index")+"#form")
    if not data["mobile"].isdigit() or len(data["mobile"]) != 10:
        flash("Mobile No. must contain 10 digits.")
        return redirect(url_for("index")+"#form")
    conn=get_db()
    try:
        conn.execute("""INSERT INTO vendors
        (vendor_name,alias,ledger_nature,class_group,address,city,district,state,pin_code,gstin,gst_date,pan,aadhaar,legal_name,dealer_type,contact_person,mobile,phone,email,status,created_on)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        tuple(data[f] for f in FIELDS)+("Active",datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        flash("Vendor saved successfully.")
    except sqlite3.IntegrityError:
        flash("Duplicate vendor name. Record was not saved.")
    finally:
        conn.close()
    return redirect(url_for("index"))

@app.post("/vendors/<int:vid>/delete")
def delete_vendor(vid):
    conn=get_db()
    conn.execute("DELETE FROM vendors WHERE id=?", (vid,))
    conn.commit(); conn.close()
    flash("Vendor deleted.")
    return redirect(url_for("index"))

@app.post("/vendors/clear")
def clear_database():
    conn=get_db()
    conn.execute("DELETE FROM vendors")
    conn.commit(); conn.close()
    flash("All vendor records cleared.")
    return redirect(url_for("index"))

@app.get("/api/vendors/<int:vid>")
def api_vendor(vid):
    conn=get_db()
    row=conn.execute("SELECT * FROM vendors WHERE id=?", (vid,)).fetchone()
    conn.close()
    return jsonify(dict(row) if row else {})

if __name__=="__main__":
    init_db()
    app.run(debug=True)
