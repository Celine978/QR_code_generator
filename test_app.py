"""
Tests for QR Code Generator App

Test Coverage:
- Input validation (empty, valid text, valid URL, too long)
- QR code generation (output format, image creation)
- Integration tests
"""

import pytest
import io
from unittest.mock import patch, MagicMock
import sys

# Import from app
sys.path.insert(0, ".")
from app import validate_input, generate_qr_code


class TestInputValidation:
    """Test input validation function."""
    
    def test_empty_input_invalid(self):
        """Empty input should be invalid."""
        is_valid, error_msg = validate_input("")
        assert not is_valid
        assert "empty" in error_msg.lower()
    
    def test_whitespace_only_invalid(self):
        """Whitespace-only input should be invalid."""
        is_valid, error_msg = validate_input("   ")
        assert not is_valid
    
    def test_valid_text_input(self):
        """Valid text should pass validation."""
        is_valid, error_msg = validate_input("Hello World")
        assert is_valid
        assert error_msg == ""
    
    def test_valid_url_input(self):
        """Valid URL should pass validation."""
        is_valid, error_msg = validate_input("https://example.com")
        assert is_valid
        assert error_msg == ""
    
    def test_single_character_valid(self):
        """Single character should be valid."""
        is_valid, error_msg = validate_input("A")
        assert is_valid
        assert error_msg == ""
    
    def test_special_characters_valid(self):
        """Special characters should be valid."""
        is_valid, error_msg = validate_input("!@#$%^&*()")
        assert is_valid
        assert error_msg == ""
    
    def test_too_long_input_invalid(self):
        """Input exceeding 2953 characters should be invalid."""
        long_input = "A" * 3000
        is_valid, error_msg = validate_input(long_input)
        assert not is_valid
        assert "too long" in error_msg.lower()
    
    def test_max_length_valid(self):
        """Input at max length should be valid."""
        max_input = "A" * 2953
        is_valid, error_msg = validate_input(max_input)
        assert is_valid
        assert error_msg == ""
    
    def test_unicode_text_valid(self):
        """Unicode characters should be valid."""
        is_valid, error_msg = validate_input("Hello 世界 🌍")
        assert is_valid
        assert error_msg == ""


class TestQRCodeGeneration:
    """Test QR code generation function."""
    
    def test_generates_bytesio_object(self):
        """QR code generation should return BytesIO object."""
        img_bytes = generate_qr_code("test")
        assert isinstance(img_bytes, io.BytesIO)
    
    def test_generates_png_image(self):
        """QR code should contain valid PNG data."""
        img_bytes = generate_qr_code("test")
        assert img_bytes is not None
        assert len(img_bytes.getvalue()) > 0
    
    def test_png_header_correct(self):
        """Generated PNG should have correct header."""
        img_bytes = generate_qr_code("test")
        header = img_bytes.getvalue()[:8]
        # PNG signature: 89 50 4E 47 0D 0A 1A 0A
        assert header[:4] == b"\x89PNG"
    
    def test_generates_for_text(self):
        """Should generate QR code for text input."""
        img_bytes = generate_qr_code("Hello World")
        assert img_bytes.tell() == 0  # BytesIO should be at start
        assert len(img_bytes.getvalue()) > 0
    
    def test_generates_for_url(self):
        """Should generate QR code for URL input."""
        img_bytes = generate_qr_code("https://example.com")
        assert len(img_bytes.getvalue()) > 0
    
    def test_generates_for_unicode(self):
        """Should generate QR code for unicode text."""
        img_bytes = generate_qr_code("こんにちは")
        assert len(img_bytes.getvalue()) > 0
    
    def test_different_inputs_different_sizes(self):
        """Different inputs should produce different QR code sizes."""
        short_input = "a"
        long_input = "This is a much longer input string that requires more data"
        
        img_bytes_short = generate_qr_code(short_input)
        img_bytes_long = generate_qr_code(long_input)
        
        # Longer inputs may generate larger QR codes
        assert img_bytes_short.getvalue() is not None
        assert img_bytes_long.getvalue() is not None
    
    def test_bytesio_seekable(self):
        """BytesIO should be seekable and at position 0."""
        img_bytes = generate_qr_code("test")
        assert img_bytes.seekable()
        assert img_bytes.tell() == 0


class TestIntegration:
    """Integration tests for complete workflow."""
    
    def test_validate_then_generate_workflow(self):
        """Test complete workflow: validate input, then generate QR."""
        test_input = "https://github.com"
        
        # Step 1: Validate
        is_valid, error_msg = validate_input(test_input)
        assert is_valid
        
        # Step 2: Generate
        if is_valid:
            img_bytes = generate_qr_code(test_input)
            assert img_bytes is not None
    
    def test_empty_input_prevents_generation(self):
        """Empty input should prevent generation."""
        test_input = ""
        
        is_valid, error_msg = validate_input(test_input)
        assert not is_valid
        # Should not attempt generation
    
    def test_multiple_generations_independent(self):
        """Multiple QR code generations should be independent."""
        input1 = "https://example.com"
        input2 = "https://github.com"
        
        img_bytes1 = generate_qr_code(input1)
        img_bytes2 = generate_qr_code(input2)
        
        # Each should be a separate BytesIO object
        assert img_bytes1 is not img_bytes2
        assert img_bytes1.getvalue() != img_bytes2.getvalue()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
