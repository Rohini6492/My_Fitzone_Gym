from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gym.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------- DATABASE MODELS ----------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Membership(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    expiry_date = db.Column(db.Date, nullable=False)

# ---------- CREATE DATABASE ----------

with app.app_context():
    db.create_all()

print("Database created successfully!")

# ---------- ROUTES ----------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/membership', methods=['POST'])
def membership():
    data = request.get_json()

    email = data.get('email')
    type_ = data.get('type')
    price = int(data.get('price'))
    duration = data.get('duration')

    start_date = datetime.strptime(
        data.get('start_date'),
        "%Y-%m-%d"
    ).date()

    # Calculate expiry date
    if "Month" in duration:
        months = int(duration.split()[0])
        expiry_date = start_date + timedelta(days=30 * months)

    elif "Year" in duration:
        years = int(duration.split()[0])
        expiry_date = start_date + timedelta(days=365 * years)

    else:
        expiry_date = start_date + timedelta(days=30)

    new_membership = Membership(
        email=email,
        type=type_,
        price=price,
        duration=duration,
        start_date=start_date,
        expiry_date=expiry_date
    )

    db.session.add(new_membership)
    db.session.commit()

    return jsonify({
        "success": True,
        "expiry": expiry_date.strftime("%d-%m-%Y")
    })

# ---------- RUN APP ----------

if __name__ == "__main__":
    app.run(debug=True)