"""
Basic SMS OTP Example
Run: python examples/basic_sms.py
"""
import sys
sys.path.append('.')

from config.settings import settings
from src.client import PlivoVerifyClient

def main():
    # Validate configuration
    settings.validate()
    
    # Initialize client
    client = PlivoVerifyClient()
    
    # Get phone number
    phone = input("Enter phone number (E.164 format, e.g., +14151234567): ")
    
    # Send OTP
    print(f"\n📤 Sending SMS OTP to {phone}...")
    result = client.send_sms_otp(phone)
    
    if not result['success']:
        print(f"❌ Error: {result['error']}")
        return
    
    print(f"✅ OTP sent! Session: {result['session_uuid']}")
    
    # Validate OTP
    otp = input("\n📱 Enter the OTP you received: ")
    
    validation = client.validate_otp(result['session_uuid'], otp)
    
    if validation.get('valid'):
        print("✅ OTP is valid! Authentication successful.")
    else:
        print(f"❌ {validation.get('message', 'Invalid OTP')}")

if __name__ == '__main__':
    main()
