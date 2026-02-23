from flask import Flask,render_template
from flask import Flask

app = Flask(__name__)

@app.route("/<int:num1>")
def home(num1):
    return render_template('index.html',n1 = num1)

@app.route("/about")
def about():
    return "This is About Page"

@app.route("/product")
def product():
    return "This is Product Page"  

@app.route("/product/laptop")
def laptop():
    return " This is Laptop Page "

@app.route("/contact")
def contact():
    return "This is contact Page"

if __name__ == "__main__":
    app.run(debug=True)
    from flask import Flask, render_template, request
import numpy as np
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

# Dummy prediction function (replace with your ML model)
def predict_next_close(data):
    # Example: just return last close + small change
    last_close = data[-1][0]
    return round(last_close + np.random.uniform(-1, 1), 2)

@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    error = None
    graph_url = None

    if request.method == "POST":
        try:
            raw_data = request.form["data"].strip().split("\n")

            if len(raw_data) != 60:
                return render_template("stindex.html", error="❌ Please enter exactly 60 rows.")

            data = []
            closes = []

            for line in raw_data:
                values = list(map(float, line.split(",")))
                if len(values) != 5:
                    return render_template("stindex.html", error="❌ Each row must have 5 values.")
                data.append(values)
                closes.append(values[0])  # Close

            data = np.array(data)

            # Predict next close
            prediction = predict_next_close(data)

            # Graph (60 closes + predicted close)
            closes_with_pred = closes + [prediction]

            plt.figure(figsize=(8, 4))
            plt.plot(range(1, 61), closes, marker="o", label="Last 60 Close")
            plt.plot(61, prediction, marker="o", markersize=10, label="Predicted Next Close")

            plt.title("Stock Close Price Trend")
            plt.xlabel("Days")
            plt.ylabel("Close Price")
            plt.legend()
            plt.grid(True)

            # Convert plot to image
            img = io.BytesIO()
            plt.tight_layout()
            plt.savefig(img, format="png")
            img.seek(0)
            graph_url = base64.b64encode(img.getvalue()).decode()
            plt.close()

        except Exception as e:
            error = f"❌ Error: {str(e)}"

    return render_template("stindex.html", prediction=prediction, error=error, graph_url=graph_url)

if __name__ == "__main__":
    app.run(debug=True)