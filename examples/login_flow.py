"""
Complete Login Flow Example
Run: python examples/login_flow.py
"""
import sys
sys.path.append('.')

from config.settings import settings
from src.client import PlivoVerifyClient
from src.use_cases.login import LoginVerification

def main():
    settings.validate()
    
    client = PlivoVerifyClient()
    login = LoginVerification(client)
    
    print("=" * 50)
    print("🔐 LOGIN VERIFICATION DEMO")
    print("=" * 50)
    
    # Simulate user login
    phone = input("\nEnter your phone number: ")
    
    # Start verification
    print("\n📤 Sending verification code...")
    result = login.start(phone)
    
    if not result.success:
        print(f"❌ {result.message}")
        return
    
    print(f"✅ {result.message}")
    
    # User enters OTP
    otp = input("\n🔢 Enter verification code: ")
    
    # Verify
    login_result = login.verify(result.session_uuid, otp, user_id="user_123")
    
    if login_result.success:
        print(f"\n✅ {login_result.message}")
        print(f"   User ID: {login_result.user_id}")
        print("   Redirecting to dashboard...")
    else:
        print(f"\n❌ {login_result.message}")
        print("   Please try again.")

if __name__ == '__main__':
    main()
