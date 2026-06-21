"""
Test SMS OTP functionality
Run: python -m pytest tests/test_sms_otp.py -v
"""
import sys
sys.path.append('.')

from config.settings import settings
from src.client import PlivoVerifyClient

# Test phone number - replace with your number
TEST_PHONE = "+14151234567"

def test_send_sms_otp():
    """Test sending SMS OTP"""
    settings.validate()
    client = PlivoVerifyClient()
    
    result = client.send_sms_otp(TEST_PHONE)
    
    assert result['success'] == True
    assert 'session_uuid' in result
    assert result['channel'] == 'sms'
    
    print(f"✅ SMS OTP sent. Session: {result['session_uuid']}")
    return result['session_uuid']

def test_validate_otp_invalid():
    """Test validation with wrong OTP"""
    settings.validate()
    client = PlivoVerifyClient()
    
    # First send an OTP
    send_result = client.send_sms_otp(TEST_PHONE)
    assert send_result['success']
    
    # Try to validate with wrong OTP
    result = client.validate_otp(send_result['session_uuid'], "000000")
    
    assert result['valid'] == False
    print("✅ Invalid OTP correctly rejected")

if __name__ == '__main__':
    print("Running SMS OTP tests...\n")
    test_send_sms_otp()
    print()
    test_validate_otp_invalid()
    print("\n✅ All tests passed!")