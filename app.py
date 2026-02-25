"""
QR Code Generator Streamlit App

Features:
- Accept text or URL input
- Generate QR codes using qrcode + Pillow
- Preview QR code image
- Download as PNG
- Input validation (empty check)
"""

import io
import streamlit as st
import qrcode


def validate_input(user_input: str) -> tuple[bool, str]:
    """
    Validate user input for QR code generation.
    
    Args:
        user_input: The text or URL to encode
        
    Returns:
        (is_valid, error_message)
    """
    if not user_input or not user_input.strip():
        return False, "Input cannot be empty"
    
    if len(user_input) > 2953:  # QR code practical limit
        return False, "Input too long (max 2953 characters)"
    
    return True, ""


def generate_qr_code(data: str) -> io.BytesIO:
    """
    Generate a QR code image from input data.
    
    Args:
        data: Text or URL to encode
        
    Returns:
        BytesIO object containing PNG image data
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to BytesIO for download
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    
    return img_bytes


def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="QR Code Generator",
        page_icon="📲",
        layout="centered",
    )
    
    st.title("📲 QR Code Generator")
    st.write("Convert text or URLs into QR codes")
    
    # Input section
    st.subheader("Input")
    user_input = st.text_area(
        "Enter text or URL:",
        placeholder="e.g., https://example.com or Hello World",
        height=100,
    )
    
    # Validation and generation
    is_valid, error_msg = validate_input(user_input)
    
    if not is_valid:
        if user_input:  # Only show error if user typed something
            st.warning(f"⚠️ {error_msg}")
        st.stop()
    
    # Generate QR code
    try:
        img_bytes = generate_qr_code(user_input)
        
        # Display section
        st.subheader("QR Code Preview")
        st.image(img_bytes, caption="Your QR Code", width=300)
        
        # Download section
        st.subheader("Download")
        st.download_button(
            label="📥 Download as PNG",
            data=img_bytes.getvalue(),
            file_name="qrcode.png",
            mime="image/png",
        )
        
        # Info section
        st.subheader("Details")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Data Length", f"{len(user_input)} chars")
        with col2:
            st.metric("Data Type", "Text/URL")
            
    except Exception as e:
        st.error(f"❌ Error generating QR code: {str(e)}")


if __name__ == "__main__":
    main()
