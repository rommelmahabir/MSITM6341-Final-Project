
"""
preview_templates.py - view the templates with sample data.
Owner: Sarvagya (development helper; no database or API needed)

Run from the project folder:
    python preview_templates.py
Then open:
    http://127.0.0.1:5002/        trip list with sample trips
    http://127.0.0.1:5002/empty   trip list with no trips
    http://127.0.0.1:5002/trip    one trip with expenses and an error message
"""

from flask import Flask, render_template

app = Flask(__name__)

# Sample data shaped exactly like what the real routes will pass in (issue #2)
SAMPLE_TRIPS = [
    {"id": 1, "name": "Tokyo Spring Trip", "home_currency": "USD",
     "budget": 3000.0, "start_date": "2027-03-10", "end_date": "2027-03-20"},
    {"id": 2, "name": "Paris Weekend", "home_currency": "USD",
     "budget": 1200.0, "start_date": "2027-05-01", "end_date": "2027-05-04"},
]

SAMPLE_EXPENSES = [
    {"id": 1, "amount": 5000.0, "currency": "JPY", "rate": 0.0067,
     "converted_amount": 33.5, "category": "Food",
     "expense_date": "2027-03-11", "used_cached_rate": 0},
    {"id": 2, "amount": 12000.0, "currency": "JPY", "rate": 0.0066,
     "converted_amount": 79.2, "category": "Transport",
     "expense_date": "2027-03-12", "used_cached_rate": 1},
]


@app.route("/")
def preview_index():
    return render_template("index.html", trips=SAMPLE_TRIPS)


@app.route("/empty")
def preview_empty():
    return render_template("index.html", trips=[])


@app.route("/trip")
def preview_trip():
    return render_template(
        "trip.html",
        trip=SAMPLE_TRIPS[0],
        expenses=SAMPLE_EXPENSES,
        errors=["Amount must be greater than 0."],
    )


if __name__ == "__main__":
    # Port 5002 so it can run alongside the real app on 5001
    app.run(debug=True, port=5002)
