# 🔐 StegaShield – PDF Steganography & Digital Signature Toolkit
## 🌐 Live Demo

[![Streamlit App](https://img.shields.io/badge/Streamlit-Live%20Demo-FF4B4B?logo=streamlit&logoColor=white)](https://steganograph.streamlit.app/)

StegaShield is an advanced PDF steganography and cryptographic integrity toolkit built using Python and Streamlit. It enables covert data hiding, file embedding, and RSA-based digital signature verification within PDF documents while preserving document readability and structure.

This project is designed for educational, research, and security experimentation purposes.

---

## 🚀 Features

### 🔏 Cryptographic Security
- RSA-2048 digital signature generation
- SHA-256 hashing for document integrity
- Public key–based signature verification
- Tamper detection for modified PDFs

### 🕵️ PDF Steganography Techniques
- Metadata steganography (hide/extract messages and files)
- Invisible text steganography using color-matched overlays
- Annotation-based steganography using invisible PDF annotations
- Full text and annotation extraction

### 🧩 File Handling
- Embed external files inside PDFs (up to 100 KB)
- Safe extraction of embedded payloads

### 🖥️ Interactive UI
- Cyberpunk glassmorphic Streamlit interface
- Modular sidebar-based feature navigation
- Real-time cryptographic feedback and secure downloads

---

## 🛠️ Tech Stack

- Programming Language: Python 3.x
- UI Framework: Streamlit
- PDF Processing: PyMuPDF (fitz), PyPDF2, ReportLab
- Cryptography: cryptography (RSA, SHA-256)
- Utilities: base64, hashlib, BytesIO

---