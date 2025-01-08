import json
import logging
from datetime import datetime, timedelta
import redis
import requests

from config import Config


class HormuudSMS:
    def __init__(self):
        # Initialize Redis client using REDIS_URL
        self.redis_client = redis.from_url(Config.REDIS_URL, decode_responses=True)

    def _fetch_token(self):
        """Fetch a new access token from Hormuud SMS API."""
        params = {
            "Username": Config.SMS_USER_NAME,
            "Password": Config.SMS_PASSWORD,
            "grant_type": 'password',
        }
        response = requests.post(
                url="https://smsapi.hormuud.com/token",
            data=params,
            headers={'Content-Type': "application/x-www-form-urlencoded"},
            timeout=10,
        )
        # response.raise_for_status()
        token_data = response.json()
        token = token_data["access_token"]
        expiry_time = int(token_data.get("expires_in", 3530))  # Default to 1 hour
        self.redis_client.setex("hormuud_sms_token", expiry_time, token)
        return token

    def get_token(self):
        """Get the token from Redis or fetch a new one if not available."""
        token = self.redis_client.get("hormuud_sms_token")
        if not token:
            logging.info("Fetching new token as none is cached in Redis.")
            token = self._fetch_token()
        return token

    def send_sms(self, phone_number, message, sender_id="BECO"):
        """Send an SMS using Hormuud SMS API."""
        try:
            token = self.get_token()
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            }
            payload = {
                "refid": "1",
                "mobile": phone_number,
                "message": message,
                "senderid": sender_id,
                "mType": -1,
                "eType": -1,
                "validity": 4,
                "delivery": 5,
                "UDH": "",
                "RequestDate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            response = requests.post(
                url=f"{Config.SMS_URL}SendSMS",
                headers=headers,
                json=payload,
                timeout=15,
                verify=False,  # Optional: Only disable verification in non-production
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logging.error(f"Error sending SMS: {e}")
            return {"error": str(e)}
