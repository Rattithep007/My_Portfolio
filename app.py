import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --- ตั้งค่า Config ตาม Agenda ---
app.secret_key = "secret_key_ja"  # จำเป็นสำหรับ Flash Messages (Agenda 2)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///portfolio.db' # ใช้ SQLite Database (Agenda 1)
app.config['UPLOAD_FOLDER'] = 'static/uploads' # โฟลเดอร์เก็บไฟล์อัปโหลด (Agenda 2)

# สร้างโฟลเดอร์เก็บไฟล์ถ้ายังไม่มี
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# --- สร้างตารางฐานข้อมูล (Model) ---
class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)

# สร้าง Database จริงๆ เมื่อเริ่มโปรแกรม
with app.app_context():
    db.create_all()

# --- Routes (หน้าเว็บต่างๆ) ---
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

# ฟีเจอร์ Upload File (Agenda 2)
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            flash('Upload file สำเร็จแล้ว!', 'success')
            return redirect(url_for('upload'))
    return render_template('upload.html')

# ฟีเจอร์เก็บข้อมูลลง Database + Flash Message (Agenda 1 & 2)
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        user_name = request.form['name']
        user_msg = request.form['message']
        
        # บันทึกลงฐานข้อมูล
        new_message = ContactMessage(name=user_name, message=user_msg)
        db.session.add(new_message)
        db.session.commit()
        
        # ส่งข้อความแจ้งเตือน (Flash Message)
        flash('ขอบคุณครับ! เราได้รับข้อความของคุณแล้ว', 'success')
        return redirect(url_for('contact'))
        
    return render_template('contact.html')

# ฟีเจอร์ Error Handling 404 (Agenda 2)
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)