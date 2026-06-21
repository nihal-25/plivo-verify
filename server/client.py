import plivo
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum

# Assuming these imports work in your project structure
# from config.settings import settings
# from src.exceptions import *

class Channel(Enum):
    SMS = 'sms'
    VOICE = 'voice'

class PlivoVerifyClient:
    """Main client for Plivo Verify operations"""
    
    def __init__(self, auth_id: str = None, auth_token: str = None, app_uuid: str = None):
        self.auth_id = auth_id or settings.PLIVO_AUTH_ID
        self.auth_token = auth_token or settings.PLIVO_AUTH_TOKEN
        self.app_uuid = app_uuid or settings.PLIVO_VERIFY_APP_UUID
        self.client = plivo.RestClient(self.auth_id, self.auth_token)
        self._sessions: Dict[str, Any] = {}
    
    def send_otp(self, phone: str, channel: Channel = Channel.SMS, 
                 callback_url: str = None) -> Dict[str, Any]:
        """
        Send OTP to a phone number
        
        Args:
            phone: Phone number in E.164 format (+14151234567)
            channel: SMS or VOICE
            callback_url: Optional webhook URL for delivery status
        
        Returns:
            dict with session_uuid and status
        """
        try:
            params = {
                'recipient': phone,
                'app_uuid': self.app_uuid,
                'channel': channel.value,
                'method': 'POST'
            }
            
            if callback_url:
                params['url'] = callback_url
            
            response = self.client.verify_session.create(**params)
            
            result = {
                'success': True,
                'session_uuid': response.session_uuid,
                'message': response.message,
                'phone': phone,
                'channel': channel.value,
                'timestamp': datetime.now().isoformat()
            }
            
            self._sessions[response.session_uuid] = result
            return result
            
        except plivo.exceptions.PlivoRestError as e:
            return {
                'success': False,
                'error': str(e),
                'phone': phone,
                'channel': channel.value
            }
    
    def send_sms_otp(self, phone: str, callback_url: str = None) -> Dict[str, Any]:
        """Send OTP via SMS"""
        return self.send_otp(phone, Channel.SMS, callback_url)
    
    def send_voice_otp(self, phone: str, callback_url: str = None) -> Dict[str, Any]:
        """Send OTP via Voice call"""
        return self.send_otp(phone, Channel.VOICE, callback_url)
    
    def validate_otp(self, session_uuid: str, otp: str) -> Dict[str, Any]:
        """
        Validate user-entered OTP
        
        Args:
            session_uuid: Session UUID from send_otp response
            otp: OTP entered by user
        
        Returns:
            dict with validation result
        """
        try:
            response = self.client.verify_session.validate(
                session_uuid=session_uuid,
                otp=otp
            )
            
            return {
                'success': True,
                'valid': True,
                'message': response.message,
                'session_uuid': session_uuid
            }
            
        except plivo.exceptions.PlivoRestError as e:
            error_msg = str(e).lower()
            
            if 'invalid' in error_msg:
                return {'success': True, 'valid': False, 'message': 'Invalid OTP'}
            elif 'expired' in error_msg:
                return {'success': True, 'valid': False, 'message': 'Session expired'}
            else:
                return {'success': False, 'error': str(e)}
    
    def get_session(self, session_uuid: str) -> Dict[str, Any]:
        """Get session details"""
        try:
            response = self.client.verify_session.get(session_uuid=session_uuid)
            return {'success': True, 'session': response}
        except plivo.exceptions.PlivoRestError as e:
            return {'success': False, 'error': str(e)}