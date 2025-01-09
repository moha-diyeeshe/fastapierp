import logging
import qrcode
import io
import pyotp
from passlib.totp import TOTP
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


class TOTPService:
    def __init__(self, interval=30, digits=6, algorithm="sha512"):
        """
        Initialize the TOTP service with default configurations.

        Args:
        interval (int): The time interval (in seconds) for OTP validity.
        digits (int): The length of the OTP (6 or 8 digits).
        algorithm (str): The hashing algorithm (e.g., "sha1", "sha256").
        """
        self.interval = interval
        self.digits = digits
        self.algorithm = algorithm

    def create_totp_instance(self, user_secret):
        """
        Create a TOTP instance for a given user's secret.

        Args:
        user_secret (str): The secret key for generating OTPs.

        Returns:
        pyotp.TOTP: A TOTP instance configured with the user's secret.
        """
        return pyotp.TOTP(
            s=user_secret,
            interval=self.interval,
            digits=self.digits,
            digest=self.algorithm,
        )

    def generate_otp(self, user_secret):
        """
            Generate an OTP for a given user's secret.

            Args:
            user_secret (str): The secret key for generating the OTP.

            Returns:
            dict: A dictionary containing the OTP and its expiration time.
        """
        totp = self.create_totp_instance(user_secret)
        token = totp.now()
        expiry = self.interval
        logging.info(f"Generated OTP: {token}, Expires in: {expiry} seconds")
        return {"OTP": token, "expires_at": expiry}

    def verify_otp(self, user_secret, otp):
        """
        Verify the provided OTP against the user's secret.

        Args:
        user_secret (str): The secret key for verifying the OTP.
        otp (str): The OTP to verify.

        Returns:
        bool: True if the OTP is valid, False otherwise.
        """
        if not isinstance(otp, str) or len(otp) not in [6, 8]:
            logging.error("Invalid OTP format")
            return False

        try:
            totp = self.create_totp_instance(user_secret)
            is_valid = totp.verify(otp)
            if is_valid:
                logging.info("OTP verification successful")
            else:
                logging.warning("OTP verification failed")
            return is_valid
        except Exception as e:
            logging.error(f"Unexpected error during OTP verification: {e}")
            return False

    @staticmethod
    def generate_user_secret():
        """
        Generate a random base32 secret for a user.

        Returns:
        str: A randomly generated base32 secret.
        """
        return pyotp.random_base32()

    def generate_qr_code(self, user_secret, username, issuer="BecoApp"):
        """
        Generate a QR code for the TOTP secret.

        Args:
            user_secret (str): The secret key for generating OTPs.
            username (str): The username of the user for whom the OTP is being generated.
            issuer (str): The name of the application or service issuing the OTP.

        Returns:
            BytesIO: The QR code image in memory.
        """
        totp = self.create_totp_instance(user_secret)

        # Generate the TOTP URI
        totp_uri = totp.provisioning_uri(name=username, issuer_name=issuer)

        # Generate the QR code
        qr = qrcode.QRCode()
        qr.add_data(totp_uri)
        qr.make(fit=True)

        # Create an in-memory bytes buffer
        img_buffer = io.BytesIO()
        qr.make_image(fill="black", back_color="white").save(img_buffer)
        img_buffer.seek(0)

        return img_buffer

