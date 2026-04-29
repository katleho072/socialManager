import time
import threading
from datetime import datetime
from typing import List, Dict
import logging

# FIXED IMPORT - use relative import
from .instagram_client import InstagramClient

logger = logging.getLogger(__name__)


class ContentScheduler:
    """Schedule Instagram posts"""

    def __init__(self, client: InstagramClient):
        self.client = client
        self.scheduled_posts = []
        self.running = False
        self.scheduler_thread = None

    def schedule_post(
            self,
            image_path: str,
            caption: str,
            post_time: datetime,
            hashtags: List[str] = None
    ):
        """Schedule a post for a specific time"""
        post_data = {
            "image_path": image_path,
            "caption": caption,
            "hashtags": hashtags or [],
            "scheduled_time": post_time,
            "status": "scheduled",
            "created_at": datetime.now()
        }

        self.scheduled_posts.append(post_data)
        logger.info(f"Scheduled post for {post_time}")
        return len(self.scheduled_posts) - 1

    def start(self):
        """Start the scheduler in a background thread"""
        if self.running:
            return

        self.running = True

        def run_scheduler():
            while self.running:
                # Check and run scheduled posts
                now = datetime.now()
                for post in self.scheduled_posts:
                    if post["status"] == "scheduled" and post["scheduled_time"] <= now:
                        self._execute_post(post)
                time.sleep(60)  # Check every minute

        self.scheduler_thread = threading.Thread(target=run_scheduler)
        self.scheduler_thread.daemon = True
        self.scheduler_thread.start()
        logger.info("Content scheduler started")

    def _execute_post(self, post_data: Dict):
        """Execute a scheduled post"""
        try:
            logger.info(f"Executing scheduled post: {post_data['image_path']}")

            result = self.client.post_image(
                image_path=post_data["image_path"],
                caption=post_data["caption"],
                hashtags=post_data["hashtags"]
            )

            if result["success"]:
                post_data["status"] = "posted"
                post_data["posted_at"] = datetime.now()
                post_data["post_id"] = result.get("post_id")
            else:
                post_data["status"] = "failed"
                post_data["error"] = result.get("error")

            logger.info(f"Post result: {post_data['status']}")

        except Exception as e:
            logger.error(f"Failed to execute scheduled post: {e}")
            post_data["status"] = "failed"
            post_data["error"] = str(e)

    def stop(self):
        """Stop the scheduler"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Content scheduler stopped")

    def get_scheduled_posts(self) -> List[Dict]:
        """Get all scheduled posts"""
        return self.scheduled_posts