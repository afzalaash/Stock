from flask import Flask,render_template,request
import os

app = Flask(__name__)

app.config['UPLOAD_PATH'] = 'static/images'

@app.route("/")
def route():
    return render_template('index.html')

@app.route('/upload',methods=['POST'])
def upload():
    file = request.files['file']
    file.save(os.path.join(app.config['UPLOAD_PATH'],file.filename))
    return 'Upload Successfully'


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