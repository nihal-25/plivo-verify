from dataclasses import dataclass
from typing import Optional

@dataclass
class LoginResult:
    success: bool
    message: str
    session_uuid: Optional[str] = None
    user_id: Optional[str] = None

class LoginVerification:
    """Handle login 2FA verification"""
    
    def __init__(self, client):
        self.client = client
    
    def start(self, phone: str, prefer_voice: bool = False) -> LoginResult:
        """Initiate login verification"""
        if prefer_voice:
            result = self.client.send_voice_otp(phone)
        else:
            result = self.client.send_sms_otp(phone)
        
        if result['success']:
            return LoginResult(
                success=True,
                message=f"OTP sent via {result['channel']}",
                session_uuid=result['session_uuid']
            )
        return LoginResult(success=False, message=result.get('error', 'Failed to send OTP'))
    
    def verify(self, session_uuid: str, otp: str, user_id: str = None) -> LoginResult:
        """Verify the login OTP"""
        result = self.client.validate_otp(session_uuid, otp)
        
        if result.get('valid'):
            return LoginResult(
                success=True,
                message="Login successful",
                session_uuid=session_uuid,
                user_id=user_id
            )
        return LoginResult(success=False, message=result.get('message', 'Invalid OTP'))
