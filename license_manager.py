# license_manager.py
import hashlib
import json
import logging
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LicenseManager:
    """License management system for Social Pilot SA"""

    def __init__(self):
        self.license_file = "license.json"
        self.trial_file = "trial_data.json"

        # Product configuration
        self.product_name = "Social Pilot SA"
        self.product_version = "1.0.0"

        # Trial settings
        self.trial_days = 7
        self.trial_posts = 10  # Total posts allowed in trial

        # Initialize
        self.license_data = self.load_license()
        self.trial_data = self.load_trial_data()

    def load_license(self) -> Dict:
        """Load license data from file"""
        if os.path.exists(self.license_file):
            try:
                with open(self.license_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load license: {e}")
        return {"status": "none", "license_key": None, "license_type": None, "expiry_date": None}

    def save_license(self, data: Dict):
        """Save license data to file"""
        try:
            with open(self.license_file, 'w') as f:
                json.dump(data, f, indent=2)
            self.license_data = data
            logger.info("License saved successfully")
        except Exception as e:
            logger.error(f"Failed to save license: {e}")

    def load_trial_data(self) -> Dict:
        """Load trial data"""
        if os.path.exists(self.trial_file):
            try:
                with open(self.trial_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load trial data: {e}")

        # Create new trial
        trial_data = {
            "start_date": datetime.now().isoformat(),
            "end_date": (datetime.now() + timedelta(days=self.trial_days)).isoformat(),
            "posts_used": 0,
            "posts_allowed": self.trial_posts,
            "trial_id": str(uuid.uuid4())[:8]
        }
        self.save_trial_data(trial_data)
        return trial_data

    def save_trial_data(self, data: Dict):
        """Save trial data"""
        try:
            with open(self.trial_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save trial data: {e}")

    def generate_license_key(self, license_type: str = "monthly") -> str:
        """Generate a license key (for your use, not customer-facing)"""
        base = f"{license_type}-{uuid.uuid4()}-{datetime.now().timestamp()}"
        hashed = hashlib.sha256(base.encode()).hexdigest()[:20]
        return f"SP-{hashed.upper()}"

    def verify_license_key(self, license_key: str) -> Tuple[bool, str, Dict]:
        """
        Verify a license key

        Returns: (is_valid, message, license_info)
        """
        # Remove any whitespace
        license_key = license_key.strip()

        # Check format
        if not license_key.startswith("SP-"):
            return False, "Invalid license key format. License keys start with 'SP-'", {}

        if len(license_key) != 25:  # SP- + 20 chars
            return False, "Invalid license key length", {}

        # For now, we'll do offline verification
        # In production, you would call Gumroad API

        # Example offline verification (you'll replace this with Gumroad API)
        try:
            # This is a simplified check. In reality, you would:
            # 1. Call Gumroad API to verify the license
            # 2. Check if it's for your product
            # 3. Check if it's not refunded/chargeback

            # Simulate API call delay
            import time
            time.sleep(0.5)

            # Parse license type from key
            if "MONTHLY" in license_key:
                license_type = "monthly"
                expiry_days = 30
            elif "YEARLY" in license_key:
                license_type = "yearly"
                expiry_days = 365
            elif "LIFETIME" in license_key:
                license_type = "lifetime"
                expiry_days = 36500  # 100 years
            else:
                return False, "Invalid license type in key", {}

            # Create license data
            license_info = {
                "license_key": license_key,
                "license_type": license_type,
                "activated_date": datetime.now().isoformat(),
                "expiry_date": (datetime.now() + timedelta(days=expiry_days)).isoformat(),
                "status": "active",
                "product": self.product_name,
                "version": self.product_version
            }

            return True, f"License activated successfully! Type: {license_type}", license_info

        except Exception as e:
            return False, f"License verification error: {str(e)}", {}

    def activate_license(self, license_key: str) -> Tuple[bool, str]:
        """Activate a license key"""
        is_valid, message, license_info = self.verify_license_key(license_key)

        if is_valid:
            self.save_license(license_info)
            return True, message
        else:
            return False, message

    def check_license_status(self) -> Dict:
        """Check current license status"""
        status = {
            "has_license": False,
            "license_type": None,
            "days_remaining": 0,
            "is_trial": False,
            "trial_days_remaining": 0,
            "trial_posts_remaining": 0,
            "can_post": False,
            "message": ""
        }

        # Check paid license
        if self.license_data.get("status") == "active":
            status["has_license"] = True
            status["license_type"] = self.license_data.get("license_type")

            # Check expiry
            expiry_str = self.license_data.get("expiry_date")
            if expiry_str:
                expiry_date = datetime.fromisoformat(expiry_str)
                days_remaining = (expiry_date - datetime.now()).days
                status["days_remaining"] = max(0, days_remaining)

                if days_remaining > 0:
                    status["can_post"] = True
                    status[
                        "message"] = f"Active {self.license_data.get('license_type')} license ({days_remaining} days remaining)"
                else:
                    status["message"] = "License expired"
            else:
                status["can_post"] = True
                status["message"] = f"Active {self.license_data.get('license_type')} license"

        # Check trial
        else:
            end_date = datetime.fromisoformat(self.trial_data["end_date"])
            days_remaining = (end_date - datetime.now()).days

            if days_remaining > 0 and self.trial_data["posts_used"] < self.trial_data["posts_allowed"]:
                status["is_trial"] = True
                status["trial_days_remaining"] = days_remaining
                status["trial_posts_remaining"] = self.trial_data["posts_allowed"] - self.trial_data["posts_used"]
                status["can_post"] = True
                status[
                    "message"] = f"Trial: {status['trial_posts_remaining']} posts left, {days_remaining} days remaining"
            else:
                if days_remaining <= 0:
                    status["message"] = "Trial period expired"
                else:
                    status["message"] = "Trial posts limit reached"

        return status

    def increment_post_count(self):
        """Increment post count for trial users"""
        status = self.check_license_status()

        if status["is_trial"]:
            self.trial_data["posts_used"] += 1
            self.save_trial_data(self.trial_data)
            logger.info(f"Trial post count: {self.trial_data['posts_used']}/{self.trial_data['posts_allowed']}")

    def can_post_now(self) -> Tuple[bool, str]:
        """Check if user can post based on license/trial status"""
        status = self.check_license_status()

        if not status["can_post"]:
            return False, status["message"]

        # Additional checks for trial users
        if status["is_trial"]:
            if self.trial_data["posts_used"] >= self.trial_data["posts_allowed"]:
                return False, "Trial posts limit reached. Please purchase a license."

        return True, status["message"]

    def get_license_info_display(self) -> str:
        """Get formatted license info for display"""
        status = self.check_license_status()

        if status["has_license"]:
            info = f"✅ {status['license_type'].upper()} LICENSE ACTIVE\n"
            if status["days_remaining"] > 0:
                info += f"Expires in: {status['days_remaining']} days\n"
            info += f"Key: {self.license_data.get('license_key', '')[:8]}...\n"
            return info

        elif status["is_trial"]:
            info = f"🆓 FREE TRIAL ACTIVE\n"
            info += f"Posts remaining: {status['trial_posts_remaining']}/{self.trial_data['posts_allowed']}\n"
            info += f"Days remaining: {status['trial_days_remaining']}\n"
            info += f"Trial ID: {self.trial_data['trial_id']}\n"
            return info

        else:
            return "❌ NO VALID LICENSE\nPlease activate a license or start trial"