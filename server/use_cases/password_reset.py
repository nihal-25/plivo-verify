from dataclasses import dataclass
from typing import Optional

@dataclass
class ResetResult:
    success: bool
    message: str
    session_uuid: Optional[str] = None
    reset_token: Optional[str] = None

class PasswordResetVerification:
    """Handle password reset verification"""
    
    def __init__(self, client):
        self.client = client
    
    def start(self, phone: str) -> ResetResult:
        """Initiate password reset"""
        result = self.client.send_sms_otp(phone)
        
        if result['success']:
            return ResetResult(
                success=True,
                message="Reset code sent",
                session_uuid=result['session_uuid']
            )
        return ResetResult(success=False, message=result.get('error'))
    
    def verify(self, session_uuid: str, otp: str) -> ResetResult:
        """Verify reset code and generate reset token"""
        import secrets
        
        result = self.client.validate_otp(session_uuid, otp)
        
        if result.get('valid'):
            reset_token = secrets.token_urlsafe(32)
            return ResetResult(
                success=True,
                message="Identity verified",
                session_uuid=session_uuid,
                reset_token=reset_token
            )
        return ResetResult(success=False, message="Invalid code")
