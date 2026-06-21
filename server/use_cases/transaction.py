from dataclasses import dataclass
from typing import Optional

@dataclass 
class TransactionResult:
    success: bool
    message: str
    session_uuid: Optional[str] = None
    transaction_id: Optional[str] = None
    amount: Optional[float] = None

class TransactionVerification:
    """Handle high-value transaction verification"""
    
    def __init__(self, client):
        self.client = client
        self.voice_threshold = 1000.0  # Use voice for amounts over $1000
    
    def start(self, phone: str, amount: float, transaction_id: str = None) -> TransactionResult:
        """Start transaction verification"""
        # Use voice for high-value transactions
        if amount >= self.voice_threshold:
            result = self.client.send_voice_otp(phone)
        else:
            result = self.client.send_sms_otp(phone)
        
        if result['success']:
            return TransactionResult(
                success=True,
                message=f"Verification sent for ${amount:.2f}",
                session_uuid=result['session_uuid'],
                transaction_id=transaction_id,
                amount=amount
            )
        return TransactionResult(success=False, message=result.get('error'))
    
    def confirm(self, session_uuid: str, otp: str) -> TransactionResult:
        """Confirm the transaction with OTP"""
        result = self.client.validate_otp(session_uuid, otp)
        
        if result.get('valid'):
            return TransactionResult(
                success=True,
                message="Transaction approved",
                session_uuid=session_uuid
            )
        return TransactionResult(success=False, message="Transaction denied - invalid OTP")
