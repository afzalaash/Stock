from flask import Flask, render_template
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import io, base64
import os

from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler

app = Flask(__name__)

# ✅ Load model
MODEL_PATH = os.path.join(os.path.dirname(__file__), "stock1.h5")
model = load_model(MODEL_PATH)

# ✅ Load CSV (absolute path)
CSV_PATH = os.path.join(os.path.dirname(__file__), "AAPL.csv")

if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"AAPL.csv not found here: {CSV_PATH}")

df = pd.read_csv(CSV_PATH)

# Date fix
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date")

# Required columns
df = df[["Date", "Close", "High", "Low", "Open", "Volume"]]


@app.route("/")
def index():
    try:
        # Last 60 rows
        last_60 = df.tail(60)

        # input (60,5)
        data = last_60[["Close", "High", "Low", "Open", "Volume"]].values

        # scale
        scaler = MinMaxScaler()
        scaled_data = scaler.fit_transform(data)

        X = scaled_data.reshape(1, 60, 5)

        # predict
        pred_scaled = model.predict(X, verbose=0)[0][0]

        # inverse close only
        dummy = np.zeros((1, 5))
        dummy[0][0] = pred_scaled
        pred_close = scaler.inverse_transform(dummy)[0][0]

        closes = last_60["Close"].tolist()
        dates = last_60["Date"].dt.strftime("%Y-%m-%d").tolist()

        # plot
        plt.figure(figsize=(12, 5))
        plt.plot(dates, closes, linewidth=2, label="Last 60 Close")
        plt.scatter("Next Day", pred_close, s=120, label="Predicted Close")

        plt.title("Stock Close Price Prediction")
        plt.xlabel("Date")
        plt.ylabel("Close Price")
        plt.xticks(rotation=45)
        plt.grid(True, linestyle="--", alpha=0.4)
        plt.legend()
        plt.tight_layout()

        img = io.BytesIO()
        plt.savefig(img, format="png")
        img.seek(0)

        graph_url = base64.b64encode(img.getvalue()).decode()
        plt.close()

        return render_template("predindex.html",
                               graph_url=graph_url,
                               pred_close=round(float(pred_close), 2))

    except Exception as e:
        return render_template("predindex.html", error=str(e))


if __name__ == "__main__":
    app.run(debug=True)

