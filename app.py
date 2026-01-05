import streamlit as st
import base64
import hashlib
from io import BytesIO
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import white, black
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature
import fitz

# ---------- MUST BE FIRST STREAMLIT COMMAND ----------
st.set_page_config(page_title="PDF Steganography Tool", layout="wide")

# ---------- ADVANCED CYBERPUNK / GLASSMORPHIC UI ----------
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;500;600;700&display=swap');

    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    html, body, [class*="css"] {
        font-family: 'Rajdhani', 'Fira Mono', monospace;
        background: #0a0a0a;
        color: #e0e7ff;
        overflow-x: hidden;
    }

    /* Animated Background */
    .animated-bg {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: -1;
        background: radial-gradient(circle at 20% 80%, rgba(120,119,198,0.3) 0%, transparent 50%),
                    radial-gradient(circle at 80% 20%, rgba(255,119,198,0.3) 0%, transparent 50%),
                    radial-gradient(circle at 40% 40%, rgba(120,219,255,0.3) 0%, transparent 50%);
        animation: pulse 4s ease-in-out infinite alternate;
    }

    @keyframes pulse {
        0% { opacity: 0.7; transform: scale(1); }
        100% { opacity: 1; transform: scale(1.05); }
    }

    /* Main Container */
    .css-18e3th9 {
        background: rgba(15, 15, 25, 0.9);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 24px;
        box-shadow: 
            0 25px 50px -12px rgba(0, 0, 0, 0.7),
            0 0 0 1px rgba(56, 189, 248, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.1);
        position: relative;
        overflow: hidden;
    }

    .css-18e3th9::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(56, 189, 248, 0.1), transparent);
        animation: shimmer 3s infinite;
    }

    @keyframes shimmer {
        0% { left: -100%; }
        100% { left: 100%; }
    }

    /* Sidebar */
    .stSidebar {
        background: rgba(10, 10, 20, 0.95) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(56, 189, 248, 0.3);
        box-shadow: 
            5px 0 25px rgba(0, 0, 0, 0.5),
            inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }

    [data-testid="stSidebarNav"] {
        background: transparent;
        border: none;
        padding: 0;
    }

    /* Title Styling */
    .main-title {
        font-family: 'Orbitron', monospace;
        font-weight: 900;
        font-size: clamp(2.5rem, 5vw, 4rem);
        background: linear-gradient(135deg, #38bdf8 0%, #7c3aed 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 0 30px rgba(56, 189, 248, 0.5);
        letter-spacing: 0.1em;
        position: relative;
        animation: glow 2s ease-in-out infinite alternate;
    }

    @keyframes glow {
        from { filter: drop-shadow(0 0 20px #38bdf8); }
        to { filter: drop-shadow(0 0 30px #38bdf8); }
    }

    .subtitle {
        font-family: 'Rajdhani', sans-serif;
        font-weight: 500;
        font-size: 1.3em;
        color: #94a3b8;
        background: linear-gradient(135deg, rgba(56, 189, 248, 0.8), rgba(124, 58, 237, 0.8));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-top: 0.5rem;
    }

    /* Feature Cards */
    .feature-card {
        background: rgba(20, 20, 35, 0.8);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(56, 189, 248, 0.2);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 
            0 20px 40px rgba(0, 0, 0, 0.3),
            0 0 0 1px rgba(56, 189, 248, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.05);
        position: relative;
        transition: all 0.3s ease;
    }

    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 
            0 30px 60px rgba(56, 189, 248, 0.2),
            0 0 0 1px rgba(56, 189, 248, 0.3);
        border-color: rgba(56, 189, 248, 0.5);
    }

    .feature-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #38bdf8, #7c3aed, #ec4899);
        border-radius: 20px 20px 0 0;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, rgba(56, 189, 248, 0.9) 0%, rgba(59, 130, 246, 0.9) 50%, rgba(124, 58, 237, 0.9) 100%);
        color: #ffffff;
        border: none;
        border-radius: 16px;
        font-family: 'Rajdhani', sans-serif;
        font-weight: 600;
        font-size: 1.1em;
        padding: 12px 28px;
        position: relative;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 
            0 8px 25px rgba(56, 189, 248, 0.3),
            0 4px 12px rgba(0, 0, 0, 0.2),
            inset 0 1px 0 rgba(255, 255, 255, 0.2);
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 
            0 15px 35px rgba(56, 189, 248, 0.4),
            0 8px 20px rgba(0, 0, 0, 0.3);
        background: linear-gradient(135deg, rgba(59, 130, 246, 1) 0%, rgba(124, 58, 237, 1) 50%, rgba(236, 72, 153, 1) 100%);
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    /* Download Button */
    .stDownloadButton > button {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.95) 0%, rgba(56, 189, 248, 0.95) 100%);
        box-shadow: 
            0 8px 25px rgba(16, 185, 129, 0.3),
            0 4px 12px rgba(0, 0, 0, 0.2);
    }

    .stDownloadButton > button:hover {
        box-shadow: 
            0 15px 35px rgba(16, 185, 129, 0.4),
            0 8px 20px rgba(0, 0, 0, 0.3);
        background: linear-gradient(135deg, rgba(56, 189, 248, 1) 0%, rgba(16, 185, 129, 1) 100%);
    }

    /* Inputs */
    .stTextInput > div > div > input,
    .stTextArea > textarea {
        background: rgba(25, 25, 40, 0.8);
        backdrop-filter: blur(10px);
        color: #e0e7ff;
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 12px;
        padding: 12px 16px;
        font-size: 1em;
        font-family: 'Rajdhani', monospace;
        transition: all 0.3s ease;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > textarea:focus {
        border-color: rgba(56, 189, 248, 0.7);
        box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.1);
        outline: none;
    }

    /* File Uploader */
    .stFileUploader > div > div {
        background: rgba(25, 25, 40, 0.6);
        border: 2px dashed rgba(56, 189, 248, 0.4);
        border-radius: 16px;
        transition: all 0.3s ease;
    }

    .stFileUploader > div > div:hover {
        border-color: rgba(56, 189, 248, 0.7);
        background: rgba(25, 25, 40, 0.8);
        box-shadow: 0 0 20px rgba(56, 189, 248, 0.2);
    }

    /* Sidebar Radio */
    .stRadio > div {
        background: rgba(25, 25, 40, 0.7);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        border: 1px solid rgba(56, 189, 248, 0.2);
        padding: 1.5rem;
        margin: 0.5rem 0;
    }

    .stRadio > label > div {
        color: #e0e7ff;
        font-weight: 500;
        font-size: 1.1em;
    }

    /* Code Blocks */
    .stCode {
        background: rgba(20, 20, 35, 0.9);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(56, 189, 248, 0.2);
        border-radius: 12px;
        font-family: 'Fira Mono', monospace;
    }

    /* Alerts */
    .stAlert {
        backdrop-filter: blur(15px);
        border-radius: 16px;
        border: 1px solid rgba(56, 189, 248, 0.3);
        padding: 1.5rem;
        margin: 1rem 0;
    }

    /* Columns */
    [data-testid="column"] {
        background: rgba(20, 20, 35, 0.6);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 1.5rem;
        border: 1px solid rgba(56, 189, 248, 0.1);
    }

    /* Status Emojis */
    .status-success { color: #10b981; text-shadow: 0 0 10px rgba(16, 185, 129, 0.5); }
    .status-error { color: #ef4444; text-shadow: 0 0 10px rgba(239, 68, 68, 0.5); }
    .status-warning { color: #f59e0b; text-shadow: 0 0 10px rgba(245, 158, 11, 0.5); }

    /* Responsive */
    @media (max-width: 768px) {
        .feature-card { margin: 0.5rem; padding: 1.5rem; }
        .stButton > button { padding: 10px 20px; font-size: 1em; }
    }
    </style>

    <div class="animated-bg"></div>
""", unsafe_allow_html=True)


# ---------- Helper Functions (UNCHANGED) ----------
def hash_pdf(file_data):
    return hashlib.sha256(file_data).hexdigest()


def hide_invisible_text(uploaded_pdf, text, bg_color=(1, 1, 1)):
    words = text.strip().split()
    if len(words) < 2:
        raise ValueError("At least two words required")
    first_word = words[0]
    hidden_part = ' '.join(words[1:])
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.setFont("Helvetica-Bold", 36)
    can.setFillColor(black)
    can.drawString(100, 500, first_word)
    can.setFont("Helvetica", 12)
    can.setFillColorRGB(*bg_color)
    text_width = can.stringWidth(first_word, "Helvetica-Bold", 36)
    can.drawString(100 + text_width + 5, 500, hidden_part)
    can.save()
    packet.seek(0)
    new_pdf = PdfReader(packet)
    existing_pdf = PdfReader(uploaded_pdf)
    output_pdf = PdfWriter()
    for i in range(len(existing_pdf.pages)):
        page = existing_pdf.pages[i]
        if i == 0:
            page.merge_page(new_pdf.pages[0])
        output_pdf.add_page(page)
    output = BytesIO()
    output_pdf.write(output)
    output.seek(0)
    return output


# ---------- ENHANCED MAIN UI ----------
st.markdown("""
    <div style='text-align: center; padding: 2rem 1rem;'>
        <h1 class='main-title'>🔐 PDF STEGANOGRAPHY</h1>
        <p class='subtitle'>CYBERSECURE | HIDE | VERIFY | EXTRACT</p>
        <div style='height: 2px; background: linear-gradient(90deg, transparent, #38bdf8, #7c3aed, transparent); margin: 1rem 0; border-radius: 2px;'></div>
    </div>
""", unsafe_allow_html=True)

# Sidebar navigation (ENHANCED)
st.sidebar.markdown("""
    <div style='
        background: rgba(15, 15, 25, 0.95); 
        backdrop-filter: blur(20px); 
        border-radius: 20px; 
        padding: 2rem; 
        border: 1px solid rgba(56, 189, 248, 0.3);
        margin: 1rem;
        text-align: center;
    '>
        <h2 style='
            font-family: Orbitron, monospace; 
            font-weight: 900; 
            font-size: 1.4em; 
            background: linear-gradient(135deg, #38bdf8, #7c3aed); 
            -webkit-background-clip: text; 
            -webkit-text-fill-color: transparent; 
            margin-bottom: 1rem;
        '>🧬 MISSION CONTROL</h2>
        <p style='color: #94a3b8; font-size: 0.9em; margin-bottom: 1.5rem;'>Select Operation</p>
    </div>
""", unsafe_allow_html=True)

features = [
    "Digital Signature", "Verify Signature",
    "Hide in Metadata", "Extract from Metadata",
    "Hide Invisible Text", "Extract Invisible Text",
    "Hide in Annotations", "Extract from Annotations",
    "Hide File", "Extract File"
]
choice = st.sidebar.radio("Select Feature", features, index=0)

# ---------- ALL FEATURES WITH ENHANCED UI (LOGIC UNCHANGED) ----------
if choice == "Digital Signature":
    st.markdown(
        '<div class="feature-card"><h2 style="color: #38bdf8; margin-bottom: 1.5rem;">📜 DIGITAL SIGNATURE GENERATOR</h2>',
        unsafe_allow_html=True)
    st.markdown(
        '<p style="color: #94a3b8; margin-bottom: 2rem;">Generate cryptographically secure RSA signatures for PDF authenticity</p>',
        unsafe_allow_html=True)
    uploaded_file = st.file_uploader("**Upload PDF to Sign**", type="pdf", help="Choose your PDF document")
    if uploaded_file and st.button("🔐 **GENERATE SIGNATURE**", help="Create 2048-bit RSA signature"):
        with st.spinner("🔮 Computing cryptographic signature..."):
            file_data = uploaded_file.read()
            digest = hash_pdf(file_data)
            private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            signature = private_key.sign(digest.encode(), padding.PKCS1v15(), hashes.SHA256())
            public_key = private_key.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            ).decode()
        st.success("✅ **Signature Generated Successfully!** 🔒", icon="🔐")
        st.markdown("### 📊 **Signature Details**")
        col1, col2 = st.columns(2)
        with col1:
            st.code(f"**SHA256 Digest:**\n{digest}", language="text")
        with col2:
            st.code(f"**Signature (Base64):**\n{base64.b64encode(signature).decode()}", language="text")
        st.markdown("### 🔑 **Public Key (Save for Verification)**")
        st.code(public_key, language="pem")
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Verify Signature":
    st.markdown(
        '<div class="feature-card"><h2 style="color: #10b981; margin-bottom: 1.5rem;">🔍 SIGNATURE VERIFICATION</h2>',
        unsafe_allow_html=True)
    st.markdown(
        '<p style="color: #94a3b8; margin-bottom: 2rem;">Verify PDF integrity using public key cryptography</p>',
        unsafe_allow_html=True)
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("### 📄 **PDF Document**")
        uploaded_pdf = st.file_uploader("Upload PDF to verify", type="pdf", help="Document to verify")
        st.markdown("### 🔑 **Public Key**")
        public_key_pem = st.text_area("Paste Public Key PEM", height=150, help="PEM format public key")
    with col2:
        st.markdown("### ✍️ **Signature**")
        signature_input = st.text_area("Paste Base64 Signature", height=250, help="Base64 encoded signature")

    if st.button("🧪 **VERIFY AUTHENTICITY**", help="Perform cryptographic verification"):
        if uploaded_pdf and signature_input and public_key_pem:
            try:
                with st.spinner("🔍 Verifying cryptographic signature..."):
                    file_data = uploaded_pdf.read()
                    digest = hash_pdf(file_data)
                    signature = base64.b64decode(signature_input)
                    public_key = serialization.load_pem_public_key(public_key_pem.encode())
                    public_key.verify(signature, digest.encode(), padding.PKCS1v15(), hashes.SHA256())
                st.markdown(
                    '<div style="border: 2px solid #10b981; padding: 2rem; border-radius: 16px; text-align: center;"><h3 class="status-success">✅ AUTHENTIC & UNALTERED</h3><p style="color: #94a3b8;">Document matches signature perfectly</p></div>',
                    unsafe_allow_html=True)
            except InvalidSignature:
                st.markdown(
                    '<div style="border: 2px solid #ef4444; padding: 2rem; border-radius: 16px; text-align: center;"><h3 class="status-error">❌ SIGNATURE INVALID</h3><p style="color: #94a3b8;">Document has been modified or tampered</p></div>',
                    unsafe_allow_html=True)
            except Exception as e:
                st.error(f"⚠️ **Verification Error:** {str(e)}")
        else:
            st.warning("⚠️ **Please provide all inputs**")
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Hide in Metadata":
    st.markdown(
        '<div class="feature-card"><h2 style="color: #8b5cf6; margin-bottom: 1.5rem;">📥 METADATA STEGANOGRAPHY</h2>',
        unsafe_allow_html=True)
    st.markdown('<p style="color: #94a3b8; margin-bottom: 2rem;">Hide messages in invisible PDF metadata fields</p>',
                unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        uploaded_pdf = st.file_uploader("**Source PDF**", type="pdf")
    with col2:
        message = st.text_area("**Secret Message**", height=100, help="Text to embed in metadata")

    if uploaded_pdf and message and st.button("🕵️ **EMBED IN METADATA**"):
        with st.spinner("🔒 Encoding message in metadata..."):
            reader = PdfReader(uploaded_pdf)
            writer = PdfWriter()
            writer.add_metadata({"/HiddenMessage": message})
            for page in reader.pages:
                writer.add_page(page)
            output = BytesIO()
            writer.write(output)
            output.seek(0)
        st.success("✅ **Message embedded successfully!**")
        col1, col2 = st.columns(2)
        col1.markdown("### 📥 **Steganographic PDF**")
        col2.markdown('<div style="color: #10b981; font-size: 1.2em;">✅ Ready for extraction</div>',
                      unsafe_allow_html=True)
        st.download_button(
            label="⬇️ **DOWNLOAD STEGO PDF**",
            data=output,
            file_name="stego_metadata.pdf",
            mime="application/pdf"
        )
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Extract from Metadata":
    st.markdown(
        '<div class="feature-card"><h2 style="color: #ec4899; margin-bottom: 1.5rem;">📤 METADATA EXTRACTION</h2>',
        unsafe_allow_html=True)
    uploaded_pdf = st.file_uploader("**Upload Stego PDF**", type="pdf")
    if uploaded_pdf and st.button("🧬 **EXTRACT HIDDEN MESSAGE**"):
        with st.spinner("🔍 Scanning metadata..."):
            reader = PdfReader(uploaded_pdf)
            metadata = reader.metadata
            hidden = metadata.get("/HiddenMessage", None)
        if hidden:
            st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, rgba(16,185,129,0.1), rgba(56,189,248,0.1)); 
                border: 2px solid #10b981; 
                border-radius: 16px; 
                padding: 2rem; 
                text-align: center;
            '>
                <h3 style='color: #10b981; margin-bottom: 1rem;'>✅ MESSAGE FOUND</h3>
                <div style='background: rgba(20,20,35,0.8); padding: 1.5rem; border-radius: 12px; font-family: monospace; font-size: 1.1em;'>
                    {hidden}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("❌ **No hidden message detected**")
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Hide Invisible Text":
    st.markdown(
        '<div class="feature-card"><h2 style="color: #06b6d4; margin-bottom: 1.5rem;">👻 INVISIBLE TEXT STEGO</h2>',
        unsafe_allow_html=True)
    st.markdown('<p style="color: #94a3b8; margin-bottom: 2rem;">Hide text using color-matched invisible overlays</p>',
                unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        uploaded_pdf = st.file_uploader("**Source PDF**", type="pdf")
        text = st.text_input("**Text to Hide** (first word visible)", help="First word visible, rest invisible")
    with col2:
        st.markdown("### 🎨 **Color Matcher**")
        colr1, colr2, colr3 = st.columns(3)
        with colr1: r = st.number_input("**R**", 0, 255, 255, key="r")
        with colr2: g = st.number_input("**G**", 0, 255, 255, key="g")
        with colr3: b = st.number_input("**B**", 0, 255, 255, key="b")
        bg_color = (r / 255, g / 255, b / 255)

    if uploaded_pdf and text and st.button("🫥 **MAKE INVISIBLE**"):
        try:
            with st.spinner("🎨 Blending text into background..."):
                output = hide_invisible_text(uploaded_pdf, text, bg_color)
            st.success("✅ **Invisible text embedded!** 👻")
            st.download_button(
                label="⬇️ **DOWNLOAD INVISIBLE PDF**",
                data=output,
                file_name="invisible_text.pdf",
                mime="application/pdf"
            )
        except ValueError as e:
            st.error(f"❌ **Error:** {str(e)}")
        except Exception as e:
            st.error(f"⚠️ **Processing Error:** {str(e)}")
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Extract Invisible Text":
    st.markdown('<div class="feature-card"><h2 style="color: #f59e0b; margin-bottom: 1.5rem;">🔍 TEXT EXTRACTION</h2>',
                unsafe_allow_html=True)
    uploaded_pdf = st.file_uploader("**Upload PDF**", type="pdf")
    if uploaded_pdf and st.button("🧬 **EXTRACT ALL TEXT**"):
        with st.spinner("🔍 Scanning for hidden text..."):
            doc = fitz.open(stream=uploaded_pdf.read(), filetype="pdf")
            text_content = []
            for page_num, page in enumerate(doc, start=1):
                text = page.get_text("text")
                text_content.append(f"--- PAGE {page_num} ---\n{text.strip()}\n")
        st.markdown("### 📄 **Complete Text Extraction**")
        st.text_area("Extracted Content", "\n".join(text_content), height=400)
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Hide in Annotations":
    st.markdown('<div class="feature-card"><h2 style="color: #a855f7; margin-bottom: 1.5rem;">📑 ANNOTATION STEGO</h2>',
                unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        uploaded_pdf = st.file_uploader("**Source PDF**", type="pdf")
    with col2:
        message = st.text_area("**Hide in Annotation**", height=120)

    if uploaded_pdf and message and st.button("🕵️ **EMBED IN ANNOTATIONS**"):
        try:
            with st.spinner("📝 Creating invisible annotation..."):
                doc = fitz.open(stream=uploaded_pdf.read(), filetype="pdf")
                page = doc[0]
                rect = fitz.Rect(450, 750, 500, 800)
                annot = page.add_text_annot(rect, message)
                annot.set_flags(fitz.PDF_ANNOT_IS_INVISIBLE | fitz.PDF_ANNOT_IS_NO_VIEW)
                annot.set_info(title="Hidden Message", content=message)
                output = BytesIO()
                doc.save(output, deflate=True)
                output.seek(0)
            st.success("✅ **Annotation embedded successfully!**")
            st.download_button(
                label="⬇️ **DOWNLOAD ANNOTATED PDF**",
                data=output,
                file_name="stego_annotations.pdf",
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"❌ **Error:** {str(e)}")
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Extract from Annotations":
    st.markdown(
        '<div class="feature-card"><h2 style="color: #ef4444; margin-bottom: 1.5rem;">📤 ANNOTATION EXTRACTION</h2>',
        unsafe_allow_html=True)
    uploaded_pdf = st.file_uploader("**Upload Annotated PDF**", type="pdf")
    if uploaded_pdf and st.button("🧬 **EXTRACT ANNOTATIONS**"):
        try:
            with st.spinner("🔍 Scanning annotations..."):
                doc = fitz.open(stream=uploaded_pdf.read(), filetype="pdf")
                messages = []
                for page in doc:
                    for annot in page.annots():
                        if annot.type[0] == fitz.PDF_ANNOT_TEXT:
                            content = annot.info.get("content", "")
                            if content:
                                messages.append(content)
            if messages:
                st.success(f"✅ **Found {len(messages)} hidden message(s):**")
                for i, msg in enumerate(messages, 1):
                    st.markdown(f"### Message #{i}")
                    st.code(msg)
            else:
                st.warning("❌ **No hidden annotations found**")
        except Exception as e:
            st.error(f"⚠️ **Error:** {str(e)}")
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Hide File":
    st.markdown(
        '<div class="feature-card"><h2 style="color: #14b8a6; margin-bottom: 1.5rem;">📁 FILE STEGANOGRAPHY</h2>',
        unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        uploaded_pdf = st.file_uploader("**Carrier PDF**", type="pdf")
    with col2:
        uploaded_file = st.file_uploader("**File to Hide** (max 100KB)", type=['txt', 'png', 'jpg', 'jpeg', 'pdf'])

    if uploaded_pdf and uploaded_file and st.button("🕵️ **EMBED FILE**"):
        if uploaded_file.size > 100000:
            st.error("❌ **File too large** (max 100KB)")
        else:
            with st.spinner("📦 Compressing and embedding file..."):
                payload = base64.b64encode(uploaded_file.read()).decode()
                reader = PdfReader(uploaded_pdf)
                writer = PdfWriter()
                writer.add_metadata({"/HiddenMessage": payload})
                for page in reader.pages:
                    writer.add_page(page)
                output = BytesIO()
                writer.write(output)
                output.seek(0)
            st.success("✅ **File embedded successfully!**")
            st.download_button(
                label="⬇️ **DOWNLOAD FILE-CONTAINER PDF**",
                data=output,
                file_name="file_stego.pdf",
                mime="application/pdf"
            )
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Extract File":
    st.markdown('<div class="feature-card"><h2 style="color: #f97316; margin-bottom: 1.5rem;">📤 FILE EXTRACTION</h2>',
                unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        uploaded_pdf = st.file_uploader("**Upload Container PDF**", type="pdf")
    with col2:
        output_name = st.text_input("**Output Filename**", value="extracted_file", help="Name for extracted file")

    if uploaded_pdf and output_name and st.button("🧬 **EXTRACT EMBEDDED FILE**"):
        reader = PdfReader(uploaded_pdf)
        metadata = reader.metadata
        payload = metadata.get("/HiddenMessage", None)
        if payload:
            try:
                with st.spinner("📦 Decoding embedded file..."):
                    file_data = base64.b64decode(payload)
                st.success("✅ **File extracted successfully!**")
                st.download_button(
                    label="⬇️ **DOWNLOAD EXTRACTED FILE**",
                    data=file_data,
                    file_name=output_name,
                    mime="application/octet-stream"
                )
            except Exception as e:
                st.error(f"❌ **Extraction failed:** {str(e)}")
        else:
            st.warning("❌ **No embedded file found**")
    st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("""
    <div style='
        text-align: center; 
        padding: 3rem 1rem 1rem; 
        color: #64748b; 
        font-size: 0.9em;
        border-top: 1px solid rgba(56, 189, 248, 0.1);
        margin-top: 3rem;
    '>
        <p>🛡️ Built for <strong>Secure Information Hiding</strong> | Educational & Research Purposes</p>
        <p style='margin-top: 0.5rem;'>Powered by Streamlit • RSA-2048 • SHA256</p>
    </div>
""", unsafe_allow_html=True)
