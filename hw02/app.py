import os
from flask import Flask, render_template, request, send_from_directory
from datetime import datetime

app = Flask(__name__)

# Configure where to store uploaded files
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload directory exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

# POST route: Handle file uploads
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return "No file part", 400
    
    file = request.files['file']
    
    if file.filename == '':
        return "No selected file", 400

    if file:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        # Display the name of the uploaded file as requested
        return f"Successfully uploaded: {file.filename} <br><a href='/'>Back Home</a>"

# GET route: View all uploaded image files in a table
@app.route('/gallery')
def gallery():
    files_data = []
    for filename in os.listdir(app.config['UPLOAD_FOLDER']):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Get metadata: Size (in KB) and Modified Date
        stats = os.stat(file_path)
        size = round(stats.st_size / 1024, 2)  # Convert to KB
        modified_date = datetime.fromtimestamp(stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        
        files_data.append({
            'name': filename,
            'size': f"{size} KB",
            'modified': modified_date
        })
        
    return render_template('gallery.html', files=files_data)

# Route to serve/show the actual image file
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True, host= "0.0.0.0" , port=5000)