import streamlit as st
import hashlib
import datetime
import qrcode
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image

# Register Algerian font
pdfmetrics.registerFont(TTFont('Algerian', 'Algerian.ttf'))

# Blockchain basic structure
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        return hashlib.sha256(
            (str(self.index) + str(self.timestamp) + str(self.data) + str(self.previous_hash)).encode()
        ).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), "Genesis Block", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, new_data):
        prev_block = self.get_latest_block()
        new_block = Block(len(self.chain), str(datetime.datetime.now()), new_data, prev_block.hash)
        self.chain.append(new_block)
        return new_block

blockchain = Blockchain()

# Certificate generator
def generate_pdf_certificate(name, uid, course, date, cert_id):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Background border
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(6)
    c.rect(30, 30, width-60, height-60)

    # Add CU Logo
    try:
        logo = Image.open("Screenshot 2025-09-26 221419.png")
        logo = logo.resize((100, 100))
        logo_reader = ImageReader(logo)
        c.drawImage(logo_reader, 70, height-150, mask='auto')
    except:
        pass

    # Title
    c.setFont("Algerian", 36)
    c.drawCentredString(width/2, height-100, "Certificate of Completion")

    # Student details
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height-200, f"This is to certify that")

    c.setFont("Algerian", 28)
    c.drawCentredString(width/2, height-250, name)

    c.setFont("Helvetica", 18)
    c.drawCentredString(width/2, height-300, f"UID: {uid}")
    c.drawCentredString(width/2, height-330, f"has successfully completed the course")
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height-370, course)

    # Date & Cert ID
    c.setFont("Helvetica", 14)
    c.drawString(100, 150, f"Date: {date}")
    c.drawString(100, 130, f"Certificate ID: {cert_id}")

    # ✅ FIXED QR Code part
    qr_data = f"Certificate ID: {cert_id}\nName: {name}\nUID: {uid}\nCourse: {course}\nDate: {date}"
    qr = qrcode.make(qr_data)

    qr_bytes = BytesIO()
    qr.save(qr_bytes, format="PNG")
    qr_bytes.seek(0)

    qr_reader = ImageReader(qr_bytes)
    c.drawImage(qr_reader, width-200, 100, 100, 100)

    c.save()
    buffer.seek(0)
    return buffer

# Streamlit UI
st.title("🎓 Blockchain-based Certificate Verification")

menu = ["Add Certificate", "View Blockchain", "Verify Certificate"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Certificate":
    st.subheader("➕ Add Student Certificate")
    name = st.text_input("Student Name")
    uid = st.text_input("Student UID (Required)")
    course = st.text_input("Course")
    date = st.date_input("Completion Date")

    if st.button("Issue Certificate"):
        if not uid.strip():
            st.error("UID is required! Certificate cannot be issued without UID.")
        else:
            cert_id = hashlib.sha256((name + uid + course + str(date)).encode()).hexdigest()[:10]
            data = {"name": name, "uid": uid, "course": course, "date": str(date), "cert_id": cert_id}
            blockchain.add_block(data)
            pdf_file = generate_pdf_certificate(name, uid, course, date, cert_id)
            st.success(f"✅ Certificate Issued Successfully! Certificate ID: {cert_id}")
            st.download_button("📥 Download Certificate (PDF)", pdf_file, file_name=f"{name}_certificate.pdf")

elif choice == "View Blockchain":
    st.subheader("⛓️ Blockchain Records")
    for block in blockchain.chain:
        st.write(block.__dict__)

elif choice == "Verify Certificate":
    st.subheader("🔍 Verify Certificate by Student UID")
    search_uid = st.text_input("Enter UID")
    if st.button("Verify"):
        found = False
        for block in blockchain.chain:
            if isinstance(block.data, dict) and block.data.get("uid") == search_uid:
                st.success("✅ Certificate Found!")
                st.write(block.data)
                found = True
        if not found:
            st.error("❌ No certificate found for this UID.")
