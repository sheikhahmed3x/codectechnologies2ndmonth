# Secure File Sharing System

## Project Overview
This project is a secure, web-based file sharing platform developed as part of the Month 2 Internship at Codec Technologies. It ensures data confidentiality through AES-256 encryption and enforces access control via user authentication and time-limited download links.

## Key Features
1.  **User Authentication:** Restricts file upload access to authorized personnel only.
2.  **End-to-End Encryption:** Files are encrypted using AES-256 (CBC Mode) immediately upon upload. Unencrypted data is never stored on the disk.
3.  **Automatic Expiration:** Download links are valid for exactly 60 seconds. Once expired, the file is automatically deleted from the server to prevent data leaks.

## Technical Specifications
* **Language:** Python 3.x
* **Framework:** Flask
* **Cryptography Library:** PyCryptodome
* **Encryption Standard:** AES-256-CBC with PKCS7 Padding

## Proof of Concept

### 1. Access Control (Login)
*Fig 1: Secure Authentication Page restricting unauthorized access.*
![Login Page](screenshots/Access_control.png)

### 2. Encryption & Upload Success
*Fig 2: File successfully encrypted (AES-256) and secure link generated.*
![Upload Success](screenshots/encryption.png)

### 3. Encrypted Storage (Backend Proof)
*Fig 3: Backend storage showing encrypted blobs with randomized filenames.*
![Encrypted Files](screenshots/backend_ecrypted.png)

### 4. Security Mechanism (Link Expiry)
*Fig 4: Access control enforcing expiration policies to prevent data leaks.*
![Expiry Error](screenshots/link_expiry.png)

## Installation & Execution
1.  **Install Dependencies:** `pip install -r requirements.txt`
2.  **Start Server:** `python3 app.py`
3.  **Access App:** `http://127.0.0.1:5000`
4.  **Login:** `admin` / `admin123`

## Directory Structure
* `app.py`: Main application logic containing routing and encryption functions.
* `encrypted_storage/`: Secure directory where `.enc` files are stored.
* `screenshots/`: Evidence of project execution.
* `requirements.txt`: Python dependencies.
