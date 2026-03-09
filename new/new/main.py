from flask import Flask, render_template, request, redirect, url_for
import uuid
from werkzeug.utils import secure_filename
import os

UPLOAD_FOLDER = 'user_uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- FIX: Automatically create required directories on startup ---
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.join('static', 'reels'), exist_ok=True)
# -----------------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        print(request.files.keys())
        rec_id = request.form.get("uuid")
        desc = request.form.get("text")
        
        # Safely create the folder for this specific upload first
        rec_path = os.path.join(app.config['UPLOAD_FOLDER'], str(rec_id))
        os.makedirs(rec_path, exist_ok=True)
        
        input_files = []
        for key, value in request.files.items():
            file = request.files[key]
            
            # FIX 1: Ensure the user actually selected a file to prevent empty filenames!
            if file and file.filename:
                filename = secure_filename(file.filename)
                file.save(os.path.join(rec_path, filename))
                input_files.append(filename)
                print(f"Successfully uploaded: {filename}")
           
        if desc:
            with open(os.path.join(rec_path, "desc.txt"), "w") as f:
                f.write(desc)
                
        if input_files:
            with open(os.path.join(rec_path, "input.txt"), "w") as f:
                for fl in input_files:
                    f.write(f"file '{fl}'\nduration 1\n")
                f.write(f"file '{input_files[-1]}'\n")

        # FIX 2: Redirect the user to the gallery so they know it worked!
        return redirect(url_for('gallery'))

    # Generate a new ID if it's a GET request (when they first load the page)
    myid = uuid.uuid1()
    return render_template("create.html", myid=myid)

@app.route("/gallery")
def gallery():
    reels = os.listdir("static/reels")
    print(reels)
    return render_template("gallery.html", reels=reels)

if __name__ == '__main__':
    app.run(debug=True)