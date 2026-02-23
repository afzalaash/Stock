from flask import Flask, render_template, request
from datetime import datetime, timedelta
import numpy as np
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

# Dummy prediction function
def predict_next_5_close(data):
    predictions = []
    last_close = data[-1][0]

    for _ in range(5):
        next_close = round(last_close + np.random.uniform(-1, 1), 2)
        predictions.append(next_close)
        last_close = next_close

    return predictions


@app.route("/", methods=["GET", "POST"])
def index():
    graph_url = None
    error = None
    predictions = None
    prediction_dates = None
    start_date = None
    end_date = None

    if request.method == "POST":
        try:
            raw_data = request.form["data"].strip().split("\n")
            last_date_str = request.form["last_date"]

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
                closes.append(values[0])

            data = np.array(data)

            # Convert last date
            end_date_obj = datetime.strptime(last_date_str, "%Y-%m-%d")

            # Calculate start date (60 days including last date)
            start_date_obj = end_date_obj - timedelta(days=59)

            start_date = start_date_obj.strftime("%Y-%m-%d")
            end_date = end_date_obj.strftime("%Y-%m-%d")

            # 🔮 Predict next 5 closes
            predictions = predict_next_5_close(data)

            # 📅 Generate next 5 prediction dates
            prediction_dates = [
                (end_date_obj + timedelta(days=i)).strftime("%Y-%m-%d")
                for i in range(1, 6)
            ]

            # 📊 Plot graph
            plt.figure(figsize=(10, 5))

            plt.plot(range(1, 61), closes, marker="o", linewidth=2, label="Last 60 Close")
            plt.plot(range(61, 66), predictions, marker="o",
                     linestyle="--", linewidth=3,
                     label="Next 5 Days Prediction")

            plt.title("Stock Close Price Trend (Next 5 Days Prediction)",
                      fontsize=16, fontweight="bold")
            plt.xlabel("Days")
            plt.ylabel("Close Price")
            plt.grid(True)
            plt.legend()

            img = io.BytesIO()
            plt.tight_layout()
            plt.savefig(img, format="png")
            img.seek(0)

            graph_url = base64.b64encode(img.getvalue()).decode()
            plt.close()

        except Exception as e:
            error = f"❌ Error: {str(e)}"

    return render_template("predindex.html",
                           graph_url=graph_url,
                           error=error,
                           predictions=predictions,
                           prediction_dates=prediction_dates,
                           start_date=start_date,
                           end_date=end_date)


if __name__ == "__main__":
    app.run(debug=True)