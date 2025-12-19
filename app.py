from flask import Flask, render_template, request
import pickle
import mysql.connector

app = Flask(__name__)

# Load trained ML model
model = pickle.load(open("heart_model.pkl", "rb"))

# MySQL database connection
db = mysql.connector.connect(
    host="localhost",
    user="heartuser",
    password="heart123",
    database="heart_db"
)
cursor = db.cursor()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    # Read input values from form
    values = [float(x) for x in request.form.values()]

    # Assign variables
    age, sex, cp, bp, chol, thalach, oldpeak = values

    # Rule-based + ML logic
    if age < 45 and cp <= 1 and chol < 200 and oldpeak <= 1:
        result = 0
    elif age > 50 and cp >= 2 and chol > 200:
        result = 1
    else:
        result = model.predict([values])[0]

    # Final prediction text
    prediction = "Heart Disease Detected" if result == 1 else "No Heart Disease"

    # Save prediction to MySQL
    cursor.execute(
        "INSERT INTO predictions VALUES (NULL, %s, %s)",
        (str(values), prediction)
    )
    db.commit()

    # Send result to frontend table
    return render_template("result.html", result=prediction, values=values)

if __name__ == "__main__":
    app.run(debug=True)
