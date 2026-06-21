# Plivo Verify 2FA

A two-factor authentication (2FA) system built on the Plivo Verify API, supporting both SMS and Voice OTP delivery. It includes a complete Flask web application with signup, login, and dashboard flows, a reusable verification client library, example scripts, and a webhook server for delivery-status callbacks.

## Features

- SMS OTP delivery via Plivo Verify
- Voice (phone call) OTP delivery via Plivo Verify
- OTP validation with handling for invalid and expired sessions
- Flask web app: account signup, login, phone verification, and user dashboard (2FA)
- Reusable `PlivoVerifyClient` library with SMS/Voice helpers and session tracking
- Use-case modules: login verification, password reset, and high-value transaction verification (voice escalation for amounts over a threshold)
- Webhook server to receive and log Plivo Verify delivery-status callbacks
- Example scripts and interactive test suites for SMS, Voice, and validation flows

## Tech Stack

- Python 3
- Flask (web framework)
- Plivo Python SDK (Verify API)
- python-dotenv (environment configuration)

## Prerequisites

- Python 3.8+
- A Plivo account with a configured Verify application
- Plivo Auth ID, Auth Token, and Verify App UUID

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root (see `.env` / create a `.env.example`) with the following variables:

   ```
   PLIVO_AUTH_ID=your_plivo_auth_id
   PLIVO_AUTH_TOKEN=your_plivo_auth_token
   PLIVO_VERIFY_APP_UUID=your_verify_app_uuid
   CALLBACK_URL=https://your-domain.com/verify-callback   # optional
   ```

   | Variable | Required | Description |
   |---|---|---|
   | `PLIVO_AUTH_ID` | Yes | Plivo account Auth ID |
   | `PLIVO_AUTH_TOKEN` | Yes | Plivo account Auth Token |
   | `PLIVO_VERIFY_APP_UUID` | Yes | UUID of your Plivo Verify application |
   | `CALLBACK_URL` | No | Webhook URL for delivery-status callbacks |

## Usage

Run the web application:

```bash
python3 app.py
```

Then open http://localhost:5000 in your browser to sign up, log in, and verify via SMS or Voice OTP.

Run the delivery-status webhook server (separately):

```bash
python3 server/webhook.py
```

Run the example scripts and interactive tests:

```bash
python examples/basic_sms.py
python examples/login_flow.py
python tests/test_sms_otp.py
python tests/test_voice_otp.py
python tests/test_validation.py
python quick_test.py
```

## Project Structure

```
plivo-verify/
├── app.py                       # Flask web app (signup, login, verify, dashboard)
├── quick_test.py                # Interactive SMS OTP send/validate test
├── test_voice.py                # Quick voice OTP test
├── requirements.txt
├── config/
│   └── settings.py              # Environment-based settings and validation
├── server/
│   ├── client.py                # PlivoVerifyClient library
│   ├── webhook.py               # Delivery-status callback server
│   ├── exceptions.py            # Custom exception types
│   └── use_cases/
│       ├── login.py             # Login verification flow
│       ├── password_reset.py    # Password reset verification flow
│       └── transaction.py       # Transaction verification (voice escalation)
├── examples/
│   ├── basic_sms.py             # Basic SMS OTP example
│   └── login_flow.py            # End-to-end login flow example
└── tests/
    ├── test_sms_otp.py
    ├── test_voice_otp.py
    └── test_validation.py
```
