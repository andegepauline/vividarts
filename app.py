from flask import Flask, render_template, request, redirect, url_for
import boto3
from werkzeug.utils import secure_filename
from PIL import Image
import io
import os

app = Flask(__name__)

# AWS S3 configuration
S3_BUCKET = 'your-s3-bucket-name'
S3_REGION = 'your-region'  # e.g., 'us-east-1'
AWS_ACCESS_KEY = 'your-access-key'
AWS_SECRET_KEY = 'your-secret-key'

s3 = boto3.client('s3',
                  region_name=S3_REGION,
                  aws_access_key_id=AWS_ACCESS_KEY,
                  aws_secret_access_key=AWS_SECRET_KEY)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def process_image(file_stream):
    # Simple example: resize image
    img = Image.open(file_stream)
    img = img.resize((800, 800))  # resize to 800x800
    output = io.BytesIO()
    img.save(output, format=img.format)
    output.seek(0)
    return output


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    if 'photo' not in request.files:
        return "No file part", 400

    file = request.files['photo']
    if file.filename == '':
        return "No selected file", 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        processed_file = process_image(file.stream)

        # Upload to S3
        s3.upload_fileobj(
            processed_file,
            S3_BUCKET,
            filename,
            ExtraArgs={'ACL': 'public-read', 'ContentType': file.content_type}
        )

        # Generate file URL
        file_url = f"https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{filename}"
        return redirect(file_url)

    return "File type not allowed", 400


if __name__ == '__main__':
    app.run(debug=True)
