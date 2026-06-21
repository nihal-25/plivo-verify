"""
Test Voice OTP functionality
Run: python tests/test_voice_otp.py
"""
import sys
sys.path.append('.')

from config.settings import settings
from src.client import PlivoVerifyClient

# Test phone number - replace with your number
TEST_PHONE = "+14151234567"

def test_send_voice_otp():
    """Test sending Voice OTP (phone call)"""
    settings.validate()
    client = PlivoVerifyClient()
    
    print(f"📞 Initiating voice call to {TEST_PHONE}...")
    result = client.send_voice_otp(TEST_PHONE)
    
    if not result['success']:
        print(f"❌ Error: {result['error']}")
        return None
    
    assert result['success'] == True
    assert 'session_uuid' in result
    assert result['channel'] == 'voice'
    
    print(f"✅ Voice OTP call initiated!")
    print(f"   Session: {result['session_uuid']}")
    print(f"   Timestamp: {result['timestamp']}")
    
    return result['session_uuid']

def test_voice_otp_full_flow():
    """Test complete voice OTP flow with validation"""
    settings.validate()
    client = PlivoVerifyClient()
    
    phone = input("Enter your phone number (E.164 format): ")
    
    # Send voice OTP
    print(f"\n📞 Calling {phone}...")
    result = client.send_voice_otp(phone)
    
    if not result['success']:
        print(f"❌ Error: {result['error']}")
        return
    
    print(f"✅ Call initiated! Session: {result['session_uuid']}")
    print("   Listen for the OTP code in the call...")
    
    # Validate OTP
    otp = input("\n🔢 Enter the OTP from the call: ")
    
    validation = client.validate_otp(result['session_uuid'], otp)
    
    if validation.get('valid'):
        print("✅ Voice OTP validated successfully!")
    else:
        print(f"❌ Validation failed: {validation.get('message')}")

def test_voice_fallback():
    """Test SMS to Voice fallback scenario"""
    settings.validate()
    client = PlivoVerifyClient()
    
    phone = input("Enter phone number: ")
    
    # Try SMS first
    print("\n📱 Attempting SMS OTP...")
    sms_result = client.send_sms_otp(phone)
    
    if sms_result['success']:
        print(f"✅ SMS sent. Session: {sms_result['session_uuid']}")
        
        # Simulate SMS not received - fallback to voice
        fallback = input("\nDidn't receive SMS? Fallback to voice call? (y/n): ")
        
        if fallback.lower() == 'y':
            print("\n📞 Initiating voice call...")
            voice_result = client.send_voice_otp(phone)
            
            if voice_result['success']:
                print(f"✅ Voice call initiated. Session: {voice_result['session_uuid']}")
                otp = input("Enter OTP from call: ")
                validation = client.validate_otp(voice_result['session_uuid'], otp)
                print(f"Result: {'✅ Valid' if validation.get('valid') else '❌ Invalid'}")
    else:
        print(f"❌ SMS failed: {sms_result['error']}")
        print("📞 Automatically falling back to voice...")
        voice_result = client.send_voice_otp(phone)
        print(f"Voice result: {voice_result}")

if __name__ == '__main__':
    print("=" * 50)
    print("🎤 VOICE OTP TEST SUITE")
    print("=" * 50)
    
    choice = input("""
Choose test:
1. Send voice OTP (quick test)
2. Full voice OTP flow with validation
3. SMS to Voice fallback test

Enter choice (1/2/3): """)
    
    if choice == '1':
        test_send_voice_otp()
    elif choice == '2':
        test_voice_otp_full_flow()
    elif choice == '3':
        test_voice_fallback()
    else:
        print("Invalid choice")