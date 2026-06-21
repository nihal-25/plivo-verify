class PlivoVerifyError(Exception):
    """Base exception for Plivo Verify errors"""
    pass

class OTPSendError(PlivoVerifyError):
    """Error sending OTP"""
    pass

class OTPValidationError(PlivoVerifyError):
    """Error validating OTP"""
    pass

class SessionExpiredError(PlivoVerifyError):
    """Session has expired"""
    pass

class InvalidOTPError(PlivoVerifyError):
    """OTP is invalid"""
    pass
