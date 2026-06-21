"""
Test OTP Validation scenarios
Run: python tests/test_validation.py
"""
import sys
import time
sys.path.append('.')

from config.settings import settings
from src.client import PlivoVerifyClient

TEST_PHONE = "+14151234567"

def test_valid_otp():
    """Test validation with correct OTP"""
    settings.validate()
    client = PlivoVerifyClient()
    
    phone = input("Enter your phone number: ")
    
    # Send OTP
    print(f"\n📤 Sending OTP to {phone}...")
    result = client.send_sms_otp(phone)
    
    if not result['success']:
        print(f"❌ Failed to send: {result['error']}")
        return False
    
    print(f"✅ OTP sent. Session: {result['session_uuid']}")
    
    # Get correct OTP from user
    otp = input("Enter the correct OTP: ")
    
    validation = client.validate_otp(result['session_uuid'], otp)
    
    if validation.get('valid'):
        print("✅ TEST PASSED: Valid OTP accepted")
        return True
    else:
        print(f"❌ TEST FAILED: {validation.get('message')}")
        return False

def test_invalid_otp():
    """Test validation with wrong OTP"""
    settings.validate()
    client = PlivoVerifyClient()
    
    phone = input("Enter your phone number: ")
    
    # Send OTP
    print(f"\n📤 Sending OTP to {phone}...")
    result = client.send_sms_otp(phone)
    
    if not result['success']:
        print(f"❌ Failed to send: {result['error']}")
        return False
    
    print(f"✅ OTP sent. Session: {result['session_uuid']}")
    print("⚠️  Testing with WRONG OTP '000000'...")
    
    # Validate with wrong OTP
    validation = client.validate_otp(result['session_uuid'], "000000")
    
    if not validation.get('valid'):
        print("✅ TEST PASSED: Invalid OTP correctly rejected")
        return True
    else:
        print("❌ TEST FAILED: Invalid OTP was accepted!")
        return False

def test_expired_session():
    """Test validation with expired session"""
    settings.validate()
    client = PlivoVerifyClient()
    
    print("⚠️  This test requires waiting for session expiry (5+ minutes)")
    proceed = input("Continue? (y/n): ")
    
    if proceed.lower() != 'y':
        print("Skipped")
        return
    
    phone = input("Enter your phone number: ")
    
    # Send OTP
    result = client.send_sms_otp(phone)
    session_uuid = result['session_uuid']
    
    print(f"✅ OTP sent. Session: {session_uuid}")
    print("⏳ Waiting for session to expire (5 minutes)...")
    print("   (You can Ctrl+C to cancel)")
    
    # Wait for expiry
    for i in range(300, 0, -30):
        print(f"   {i} seconds remaining...")
        time.sleep(30)
    
    # Try to validate after expiry
    otp = input("Enter any OTP: ")
    validation = client.validate_otp(session_uuid, otp)
    
    if 'expired' in validation.get('message', '').lower():
        print("✅ TEST PASSED: Expired session correctly rejected")
    else:
        print(f"Result: {validation}")

def test_multiple_attempts():
    """Test multiple validation attempts"""
    settings.validate()
    client = PlivoVerifyClient()
    
    phone = input("Enter your phone number: ")
    
    result = client.send_sms_otp(phone)
    session_uuid = result['session_uuid']
    print(f"✅ OTP sent. Session: {session_uuid}")
    
    # Try wrong OTPs multiple times
    for i in range(3):
        print(f"\n--- Attempt {i+1} ---")
        otp = input("Enter OTP (try wrong ones first): ")
        validation = client.validate_otp(session_uuid, otp)
        
        if validation.get('valid'):
            print("✅ Valid OTP!")
            break
        else:
            print(f"❌ {validation.get('message')}")

def test_reuse_session():
    """Test that validated session cannot be reused"""
    settings.validate()
    client = PlivoVerifyClient()
    
    phone = input("Enter your phone number: ")
    
    # Send and validate OTP
    result = client.send_sms_otp(phone)
    session_uuid = result['session_uuid']
    print(f"✅ OTP sent. Session: {session_uuid}")
    
    otp = input("Enter correct OTP: ")
    validation = client.validate_otp(session_uuid, otp)
    
    if validation.get('valid'):
        print("✅ First validation successful")
        
        # Try to reuse same session
        print("\n🔄 Attempting to reuse session...")
        reuse = client.validate_otp(session_uuid, otp)
        
        if not reuse.get('valid'):
            print("✅ TEST PASSED: Session cannot be reused")
        else:
            print("⚠️  Session was reused (check Plivo settings)")
    else:
        print(f"❌ First validation failed: {validation}")

if __name__ == '__main__':
    print("=" * 50)
    print("🧪 OTP VALIDATION TEST SUITE")
    print("=" * 50)
    
    choice = input("""
Choose test:
1. Valid OTP test
2. Invalid OTP test  
3. Expired session test (takes 5+ min)
4. Multiple attempts test
5. Session reuse test
6. Run all quick tests (1, 2, 4)

Enter choice: """)
    
    tests = {
        '1': test_valid_otp,
        '2': test_invalid_otp,
        '3': test_expired_session,
        '4': test_multiple_attempts,
        '5': test_reuse_session,
    }
    
    if choice == '6':
        print("\n🚀 Running all quick tests...\n")
        test_valid_otp()
        print("\n" + "-" * 40 + "\n")
        test_invalid_otp()
        print("\n" + "-" * 40 + "\n")
        test_multiple_attempts()
    elif choice in tests:
        tests[choice]()
    else:
        print("Invalid choice")