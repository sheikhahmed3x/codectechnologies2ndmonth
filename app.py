import os
import time
import secrets
from flask import Flask, request, send_file, session, redirect, url_for, abort
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from io import BytesIO

app = Flask(__name__)

# --- SYSTEM CONFIGURATION ---
app.secret_key = "codec_tech_submission_key" 
UPLOAD_FOLDER = 'encrypted_storage'
MASTER_KEY = b'CodecTechnologies_Secure_Key_256' # 32-byte AES Key

# --- USER ACCESS CONTROL ---
USERS = {
    "admin": "admin123",
    "employee": "password"
}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# In-memory session storage for file links
file_links = {}

# --- CRYPTOGRAPHY ENGINE ---
def encrypt_file(file_data):
    cipher = AES.new(MASTER_KEY, AES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(file_data, AES.block_size))
    return cipher.iv + ct_bytes

def decrypt_file(encrypted_data):
    iv = encrypted_data[:16]
    ct = encrypted_data[16:]
    cipher = AES.new(MASTER_KEY, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ct), AES.block_size)

# --- APPLICATION ROUTES ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    error_msg = ""
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        if user in USERS and USERS[user] == pwd:
            session['user'] = user
            return redirect(url_for('home'))
        error_msg = "Invalid Credentials. Please try again."
            
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <title>Login - Secure File System</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f4f4; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }}
            .login-container {{ background: white; padding: 30px; border-radius: 5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); width: 300px; }}
            h2 {{ text-align: center; color: #333; margin-top: 0; }}
            input {{ width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #ddd; border-radius: 3px; box-sizing: border-box; }}
            button {{ width: 100%; padding: 10px; background-color: #0056b3; color: white; border: none; border-radius: 3px; cursor: pointer; }}
            button:hover {{ background-color: #004494; }}
            .error {{ color: red; font-size: 14px; text-align: center; }}
        </style>
    </head>
    <body>
        <div class="login-container">
            <h2>System Login</h2>
            <p class="error">{error_msg}</p>
            <form method="post">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Access System</button>
            </form>
        </div>
    </body>
    </html>
    """

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/', methods=['GET', 'POST'])
def home():
    if 'user' not in session: return redirect(url_for('login'))

    if request.method == 'POST':
        if 'file' not in request.files: return 'No file part'
        f = request.files['file']
        if f.filename == '': return 'No selected file'
        
        # 1. Encrypt Data
        file_data = f.read()
        encrypted_data = encrypt_file(file_data)
        
        # 2. Save to Secure Storage
        enc_filename = secrets.token_hex(8) + ".enc"
        path = os.path.join(UPLOAD_FOLDER, enc_filename)
        
        with open(path, 'wb') as outfile:
            outfile.write(encrypted_data)
            
        # 3. Generate Token
        token = secrets.token_urlsafe(16)
        file_links[token] = {
            'real_name': f.filename,
            'path': path,
            'expiry': time.time() + 60
        }
        
        link = request.host_url + "download/" + token
        
        return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <title>Upload Success</title>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 40px; background-color: #f9f9f9; }}
                .container {{ background: white; padding: 30px; border: 1px solid #ddd; max-width: 600px; margin: auto; }}
                h2 {{ color: #28a745; margin-top: 0; }}
                .link-box {{ background: #f0f0f0; padding: 15px; border: 1px solid #ccc; word-break: break-all; margin: 20px 0; }}
                a {{ text-decoration: none; color: #0056b3; }}
                .btn {{ display: inline-block; padding: 10px 20px; background: #6c757d; color: white; text-decoration: none; border-radius: 3px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h2>File Encrypted Successfully</h2>
                <p><strong>Original File:</strong> {f.filename}</p>
                <p><strong>Storage ID:</strong> {enc_filename}</p>
                <p><strong>Status:</strong> AES-256 Encrypted</p>
                
                <div class="link-box">
                    <strong>Secure Download Link (Expires in 60 seconds):</strong><br>
                    <a href="{link}">{link}</a>
                </div>
                
                <a href="/" class="btn">Upload Another File</a>
            </div>
        </body>
        </html>
        """

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <title>Secure File Sharing System</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 0; margin: 0; background-color: #f4f4f4; }}
            .header {{ background-color: #333; color: white; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; }}
            .header h1 {{ margin: 0; font-size: 20px; }}
            .header a {{ color: #ff6b6b; text-decoration: none; font-weight: bold; }}
            .container {{ max-width: 800px; margin: 40px auto; background: white; padding: 40px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }}
            .upload-area {{ border: 2px dashed #ccc; padding: 40px; text-align: center; margin-top: 20px; }}
            button {{ padding: 10px 20px; background-color: #0056b3; color: white; border: none; cursor: pointer; font-size: 16px; margin-top: 10px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Secure File Sharing System</h1>
            <div>User: {session['user']} | <a href="/logout">Logout</a></div>
        </div>
        <div class="container">
            <h3>Upload File for Encryption</h3>
            <p>All files are encrypted using AES-256 (CBC Mode) before storage. Download links are valid for 60 seconds.</p>
            <form method="post" enctype="multipart/form-data">
                <div class="upload-area">
                    <input type="file" name="file" required>
                    <br><br>
                    <button type="submit">Encrypt & Upload</button>
                </div>
            </form>
        </div>
    </body>
    </html>
    """

@app.route('/download/<token>')
def download(token):
    if token not in file_links: abort(404, "Invalid Link")
    
    info = file_links[token]
    
    if time.time() > info['expiry']:
        if os.path.exists(info['path']): os.remove(info['path'])
        del file_links[token]
        return """
        <div style="font-family: sans-serif; text-align: center; margin-top: 50px; color: #721c24;">
            <h1>Link Expired</h1>
            <p>This secure link is no longer valid. The file has been deleted from the server.</p>
        </div>
        """, 410
        
    try:
        with open(info['path'], 'rb') as f:
            encrypted_content = f.read()
            decrypted_content = decrypt_file(encrypted_content)
            
        return send_file(
            BytesIO(decrypted_content),
            download_name=info['real_name'],
            as_attachment=True
        )
    except Exception as e:
        return str(e)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
