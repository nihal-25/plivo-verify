import os
from dotenv import load_dotenv
import plivo

load_dotenv()

client = plivo.RestClient(os.getenv('PLIVO_AUTH_ID'), os.getenv('PLIVO_AUTH_TOKEN'))
app_uuid = os.getenv('PLIVO_VERIFY_APP_UUID')

phone = "+919902443540"
print(f"📞 Calling {phone}...")

r = client.verify_session.create(recipient=phone, app_uuid=app_uuid, channel='voice')
print(f"✅ Call initiated! Session: {r.session_uuid}")

otp = input("Enter OTP from call: ")
v = client.verify_session.validate(session_uuid=r.session_uuid, otp=otp)
print(f"✅ Result: {v.message}")
