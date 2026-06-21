import os
from dotenv import load_dotenv
import plivo

load_dotenv()

# Get credentials
auth_id = os.getenv('PLIVO_AUTH_ID')
auth_token = os.getenv('PLIVO_AUTH_TOKEN')
app_uuid = os.getenv('PLIVO_VERIFY_APP_UUID')

print("=" * 50)
print("🧪 PLIVO VERIFY - QUICK TEST")
print("=" * 50)

# Verify credentials loaded
print(f"\n✅ Auth ID: {auth_id[:8]}..." if auth_id else "❌ Missing PLIVO_AUTH_ID")
print(f"✅ Auth Token: {auth_token[:8]}..." if auth_token else "❌ Missing PLIVO_AUTH_TOKEN")
print(f"✅ App UUID: {app_uuid[:8]}..." if app_uuid else "❌ Missing PLIVO_VERIFY_APP_UUID")

if not all([auth_id, auth_token, app_uuid]):
    print("\n❌ Missing credentials. Check your .env file!")
    exit(1)

# Initialize client
client = plivo.RestClient(auth_id, auth_token)

# Get phone number
phone = input("\n📱 Enter your phone number (e.g., +14151234567): ")

# TEST 1: Send SMS OTP
print(f"\n📤 Sending SMS OTP to {phone}...")
try:
    response = client.verify_session.create(
        recipient=phone,
        app_uuid=app_uuid,
        channel='sms'
    )
    session_uuid = response.session_uuid
    print(f"✅ OTP Sent!")
    print(f"   Session UUID: {session_uuid}")
except Exception as e:
    print(f"❌ Error sending OTP: {e}")
    exit(1)

# TEST 2: Validate OTP
otp = input("\n🔢 Enter the OTP you received: ")

print(f"\n🔍 Validating OTP...")
try:
    result = client.verify_session.validate(
        session_uuid=session_uuid,
        otp=otp
    )
    print(f"✅ SUCCESS! {result.message}")
except Exception as e:
    print(f"❌ Validation failed: {e}")

print("\n" + "=" * 50)
print("✅ TEST COMPLETE")
print("=" * 50)