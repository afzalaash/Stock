from flask import Flask, render_template
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

@app.route("/")
def index():

    # Example: Fake Actual vs Predicted (you can replace with your model output)
    days = np.arange(1, 31)

    actual = np.random.uniform(200, 260, size=30)
    predicted = actual + np.random.uniform(-5, 5, size=30)

    # Create graph
    plt.figure(figsize=(10, 5))
    plt.plot(days, actual, label="Actual Close Price")
    plt.plot(days, predicted, label="Predicted Close Price")
    plt.title("Stock Close Prediction Graph")
    plt.xlabel("Days")
    plt.ylabel("Price")
    plt.legend()
    plt.grid(True)

    # Convert graph to base64
    img = io.BytesIO()
    plt.savefig(img, format="png")
    img.seek(0)
    plt.close()

    graph_url = base64.b64encode(img.getvalue()).decode("utf-8")

    return render_template("stockindex.html", graph_url=graph_url)


if __name__ == "__main__":
    app.run(debug=True)
