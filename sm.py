import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

from flask import Flask, render_template, request
import numpy as np
from tensorflow.keras.models import load_model

app = Flask(__name__)

model = load_model("stock1.h5")

@app.route("/")
def home():
    return render_template("index1.html")

@app.route("/predict", methods=["POST"])
def predict():
    # Example: user enters 60 values separated by comma
    data = request.form["text"]

    values = [float(x) for x in data.split(",")]

    input_data = np.array(values).reshape(1, 60, 1)  # ✅ LSTM shape

    result = model.predict(input_data)
    predicted_price = float(result[0][0])

    return render_template("index1.html", prediction=predicted_price)

if __name__ == "__main__":
    app.run(debug=True)
////////
from flask import Flask, render_template, request
import numpy as np
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

# Dummy prediction function (replace with your ML model)
def predict_next_close(data):
    last_close = data[-1][0]
    return round(last_close + np.random.uniform(-1, 1), 2)

@app.route("/", methods=["GET", "POST"])
def index():
    graph_url = None
    error = None
    if request.method == "POST":
        try:
            raw_data = request.form["data"].strip().split("\n")

            if len(raw_data) != 60:
                error = "❌ Please enter exactly 60 rows."
                return render_template("predindex.html", error=error)

            data = []
            closes = []

            for line in raw_data:
                values = list(map(float, line.split(",")))

                if len(values) != 5:
                    error = "❌ Each row must contain exactly 5 values (Close, High, Low, Open, Volume)."
                    return render_template("predindex.html", error=error)

                data.append(values)
                closes.append(values[0])  # Close

            data = np.array(data)

            # Predict next close
            prediction = predict_next_close(data)

            # Graph values
            closes_with_pred = closes + [prediction]

            # Plot graph
            plt.figure(figsize=(10, 5))
            plt.plot(range(1, 61), closes, marker="o", linewidth=2, label="Last 60 Close")
            plt.plot(61, prediction, marker="o", markersize=12, label="Predicted Next Close")

            plt.title("Stock Close Price Trend", fontsize=16, fontweight="bold")
            plt.xlabel("Days")
            plt.ylabel("Close Price")
            plt.grid(True, linestyle="--", alpha=0.5)
            plt.legend()

            # Convert graph to base64
            img = io.BytesIO()
            plt.tight_layout()
            plt.savefig(img, format="png")
            img.seek(0)

            graph_url = base64.b64encode(img.getvalue()).decode()
            plt.close()

        except Exception as e:
            error = f"❌ Error: {str(e)}"

    return render_template("predindex.html", graph_url=graph_url, error=error)


if __name__ == "__main__":
    app.run(debug=True)
