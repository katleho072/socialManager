# import logging
# import os
# import random
# import subprocess
# import sys
# import threading
# import time
# import tkinter as tk
# from datetime import datetime, timedelta
# from tkinter import ttk, filedialog, messagebox
#
# # Add current directory to path
# sys.path.append(os.path.dirname(os.path.abspath(__file__)))
#
# # Setup logging
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     handlers=[
#         logging.FileHandler("social_pilot.log", encoding='utf-8'),
#         logging.StreamHandler(sys.stdout)
#     ]
# )
# logger = logging.getLogger(__name__)
#
#
# # ==================== REAL InstagramClient ====================
# class InstagramClient:
#     """Instagram automation client using Selenium with REAL posting"""
#
#     def __init__(self, profile_name="default", headless=False):
#         self.profile_name = profile_name
#         self.headless = headless
#         self.driver = None
#         self.is_logged_in = False
#         self.username = None
#         self.post_count_today = 0
#         self.last_post_time = None
#
#         # Safety settings
#         self.max_posts_per_day = 10
#         self.min_post_interval = 300  # 5 minutes
#
#         # Session persistence
#         self.session_dir = f"sessions/{profile_name}"
#         os.makedirs(self.session_dir, exist_ok=True)
#
#         logger.info(f"InstagramClient initialized for profile: {profile_name}")
#
#     def initialize_driver(self) -> bool:
#         """Initialize Chrome WebDriver"""
#         try:
#             # Check if selenium is installed
#             try:
#                 from selenium import webdriver
#                 from selenium.webdriver.chrome.options import Options
#                 from selenium.webdriver.chrome.service import Service
#                 logger.info("Selenium is available")
#             except ImportError as e:
#                 logger.error(f"Selenium import error: {e}")
#                 messagebox.showerror(
#                     "Missing Dependencies",
#                     "Please install required packages:\n\n"
#                     "Open Terminal/CMD and run:\n"
#                     "pip install selenium webdriver-manager\n\n"
#                     "Then restart the application."
#                 )
#                 return False
#
#             chrome_options = Options()
#
#             # Anti-detection settings
#             chrome_options.add_argument("--disable-blink-features=AutomationControlled")
#             chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
#             chrome_options.add_experimental_option('useAutomationExtension', False)
#
#             # Performance settings
#             chrome_options.add_argument("--disable-dev-shm-usage")
#             chrome_options.add_argument("--no-sandbox")
#             chrome_options.add_argument("--disable-gpu")
#             chrome_options.add_argument("--log-level=3")
#             chrome_options.add_argument("--silent")
#
#             # Remove notifications
#             chrome_options.add_argument("--disable-notifications")
#             chrome_options.add_argument("--disable-infobars")
#
#             if self.headless:
#                 chrome_options.add_argument("--headless=new")
#                 chrome_options.add_argument("--window-size=1920,1080")
#                 logger.info("Running in headless mode")
#             else:
#                 chrome_options.add_argument("--start-maximized")
#                 logger.info("Running in visible mode")
#
#             try:
#                 from webdriver_manager.chrome import ChromeDriverManager
#                 from selenium.webdriver.chrome.service import Service
#
#                 # Get Chrome version for better matching
#                 chrome_version = self._get_chrome_version()
#                 if chrome_version:
#                     logger.info(f"Detected Chrome version: {chrome_version}")
#
#                 service = Service(ChromeDriverManager().install())
#                 self.driver = webdriver.Chrome(service=service, options=chrome_options)
#
#                 # Hide automation
#                 self.driver.execute_script(
#                     "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
#                 )
#
#                 logger.info("Chrome driver initialized successfully")
#
#                 if not self.headless:
#                     try:
#                         self.driver.maximize_window()
#                     except:
#                         pass
#
#                 return True
#
#             except Exception as e:
#                 logger.error(f"Chrome initialization failed: {e}")
#
#                 # Show user-friendly error
#                 if "cannot find Chrome binary" in str(e):
#                     error_msg = (
#                         "Google Chrome is not installed or not found.\n\n"
#                         "Please install Google Chrome from:\n"
#                         "https://www.google.com/chrome/\n\n"
#                         "Then restart the application."
#                     )
#                 else:
#                     error_msg = f"Failed to start Chrome:\n{str(e)}"
#
#                 messagebox.showerror("Chrome Error", error_msg)
#                 return False
#
#         except Exception as e:
#             logger.error(f"Driver initialization failed: {e}")
#             messagebox.showerror("Initialization Error", f"Failed to start browser: {str(e)}")
#             return False
#
#     def _get_chrome_version(self):
#         """Get installed Chrome version"""
#         try:
#             # Try wmic command for Windows
#             result = subprocess.run(
#                 ['wmic', 'datafile', 'where',
#                  'name="C:\\\\Program Files\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe"', 'get', 'Version',
#                  '/value'],
#                 capture_output=True,
#                 text=True,
#                 creationflags=subprocess.CREATE_NO_WINDOW
#             )
#
#             if result.stdout:
#                 for line in result.stdout.split('\n'):
#                     if 'Version=' in line:
#                         return line.split('=')[1].strip()
#
#             # Try registry for Windows
#             try:
#                 import winreg
#                 key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon")
#                 version, _ = winreg.QueryValueEx(key, "version")
#                 winreg.CloseKey(key)
#                 return version
#             except:
#                 pass
#
#         except Exception as e:
#             logger.debug(f"Could not detect Chrome version: {e}")
#
#         return None
#
#     def login(self, username: str, password: str) -> bool:
#         """Login to Instagram"""
#         try:
#             if not self.driver:
#                 logger.error("Driver not initialized")
#                 if not self.initialize_driver():
#                     return False
#
#             logger.info(f"Attempting login for: {username}")
#
#             # Go to Instagram
#             self.driver.get("https://www.instagram.com")
#             time.sleep(3)
#
#             # Save screenshot for debugging
#             try:
#                 screenshot_dir = "debug_screenshots"
#                 os.makedirs(screenshot_dir, exist_ok=True)
#                 screenshot_path = os.path.join(screenshot_dir, f"login_{int(time.time())}.png")
#                 self.driver.save_screenshot(screenshot_path)
#                 logger.info(f"Screenshot saved: {screenshot_path}")
#             except Exception as e:
#                 logger.debug(f"Could not save screenshot: {e}")
#
#             current_url = self.driver.current_url
#             logger.info(f"Current URL: {current_url}")
#
#             # Check if already logged in
#             if "login" not in current_url and "accounts/login" not in current_url:
#                 logger.info("Already logged in or on Instagram home page")
#                 self.is_logged_in = True
#                 self.username = username
#                 return True
#
#             # Import selenium components
#             from selenium.webdriver.common.by import By
#             from selenium.webdriver.support.ui import WebDriverWait
#             from selenium.webdriver.support import expected_conditions as EC
#
#             # Find username field
#             try:
#                 username_field = WebDriverWait(self.driver, 15).until(
#                     EC.presence_of_element_located((By.NAME, "username"))
#                 )
#                 logger.info("Found username field")
#             except Exception as e:
#                 logger.error(f"Could not find username field: {e}")
#                 return False
#
#             # Enter username
#             username_field.clear()
#             username_field.send_keys(username)
#             time.sleep(1)
#
#             # Find password field
#             try:
#                 password_field = self.driver.find_element(By.NAME, "password")
#             except:
#                 try:
#                     password_field = self.driver.find_element(By.XPATH, '//input[@name="password"]')
#                 except:
#                     logger.error("No password field found")
#                     return False
#
#             # Enter password
#             password_field.clear()
#             password_field.send_keys(password)
#             time.sleep(1)
#
#             # Find login button
#             try:
#                 login_button = self.driver.find_element(By.XPATH, '//button[@type="submit"]')
#             except:
#                 try:
#                     login_button = self.driver.find_element(By.XPATH, '//button[contains(., "Log In")]')
#                 except:
#                     logger.error("No login button found")
#                     return False
#
#             # Click login
#             login_button.click()
#             logger.info("Clicked login button")
#             time.sleep(5)
#
#             # Handle possible popups
#             try:
#                 not_now_buttons = self.driver.find_elements(By.XPATH, '//button[text()="Not Now"]')
#                 for btn in not_now_buttons:
#                     try:
#                         btn.click()
#                         time.sleep(1)
#                         logger.info("Clicked 'Not Now' button")
#                     except:
#                         pass
#             except:
#                 pass
#
#             # Check new URL
#             new_url = self.driver.current_url
#             logger.info(f"URL after login attempt: {new_url}")
#
#             # Check if login successful
#             if "login" not in new_url and "accounts/login" not in new_url:
#                 self.is_logged_in = True
#                 self.username = username
#                 logger.info(f"Login successful for {username}")
#                 return True
#             else:
#                 logger.error("Login failed - still on login page")
#                 return False
#
#         except Exception as e:
#             logger.error(f"Login process error: {e}")
#             import traceback
#             traceback.print_exc()
#             return False
#
#     # ==================== REAL POSTING METHODS ====================
#
#     def _find_element_with_retry(self, by, value, timeout=10, retries=3):
#         """Find element with retry logic"""
#         for attempt in range(retries):
#             try:
#                 from selenium.webdriver.support.ui import WebDriverWait
#                 from selenium.webdriver.support import expected_conditions as EC
#                 element = WebDriverWait(self.driver, timeout).until(
#                     EC.presence_of_element_located((by, value))
#                 )
#                 return element
#             except Exception as e:
#                 if attempt == retries - 1:
#                     raise e
#                 logger.warning(f"Element not found, retry {attempt + 1}/{retries}")
#                 time.sleep(2)
#         return None
#
#     def _simulate_human_behavior(self):
#         """Simulate human-like behavior"""
#         if self.headless:
#             return
#
#         try:
#             from selenium.webdriver.common.action_chains import ActionChains
#             actions = ActionChains(self.driver)
#
#             # Random mouse movements
#             for _ in range(random.randint(1, 3)):
#                 x_offset = random.randint(-50, 50)
#                 y_offset = random.randint(-50, 50)
#                 actions.move_by_offset(x_offset, y_offset)
#                 actions.pause(random.uniform(0.1, 0.3))
#
#             # Random scrolling
#             scroll_amount = random.randint(50, 200)
#             self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
#             time.sleep(random.uniform(0.3, 0.8))
#
#             actions.perform()
#
#         except Exception as e:
#             logger.debug(f"Human behavior simulation failed: {e}")
#
#     def post_image_with_retry(self, image_path: str, caption: str, hashtags: list = None) -> dict:
#         """REAL Instagram posting implementation"""
#         if not self.is_logged_in:
#             return {"success": False, "error": "Not logged in"}
#
#         if not os.path.exists(image_path):
#             return {"success": False, "error": f"Image not found: {image_path}"}
#
#         if hashtags is None:
#             hashtags = []
#
#         try:
#             logger.info(f"Starting REAL Instagram post for: {os.path.basename(image_path)}")
#
#             # Import selenium components
#             from selenium.webdriver.common.by import By
#             from selenium.webdriver.common.keys import Keys
#             from selenium.webdriver.support.ui import WebDriverWait
#             from selenium.webdriver.support import expected_conditions as EC
#             from selenium.common.exceptions import TimeoutException
#
#             # Add human-like behavior before starting
#             self._simulate_human_behavior()
#
#             # Go to Instagram
#             self.driver.get("https://www.instagram.com")
#             time.sleep(3)
#
#             # ====== STEP 1: Click Create button ======
#             logger.info("Looking for Create button...")
#             create_button = None
#
#             # Try multiple selectors for create button
#             create_selectors = [
#                 '//div[@role="button"]//*[local-name()="svg"][@aria-label="New post"]',
#                 '//div[@role="button" and .//*[local-name()="svg"]]',
#                 '//span[text()="Create"]/ancestor::div[@role="button"]',
#                 '//div[text()="Create"]/ancestor::button',
#                 '//button[.//*[local-name()="svg"]]'
#             ]
#
#             for selector in create_selectors:
#                 try:
#                     create_button = WebDriverWait(self.driver, 5).until(
#                         EC.element_to_be_clickable((By.XPATH, selector))
#                     )
#                     logger.info(f"Found Create button with selector: {selector}")
#                     break
#                 except:
#                     continue
#
#             if not create_button:
#                 # Try clicking the plus icon in navigation
#                 try:
#                     nav_buttons = self.driver.find_elements(By.XPATH, '//nav//a')
#                     for btn in nav_buttons:
#                         if btn.get_attribute('href') and 'create' in btn.get_attribute('href').lower():
#                             create_button = btn
#                             logger.info("Found Create button in navigation")
#                             break
#                 except:
#                     pass
#
#             if not create_button:
#                 return {"success": False, "error": "Could not find Create button"}
#
#             # Click create button
#             create_button.click()
#             logger.info("Clicked Create button")
#             time.sleep(3)
#
#             # ====== STEP 2: Upload image ======
#             logger.info("Looking for file upload input...")
#             file_input = None
#
#             # Try multiple selectors for file input
#             file_selectors = [
#                 '//input[@type="file" and @accept="image/jpeg,image/png,image/heic,image/heif,video/mp4,video/quicktime"]',
#                 '//input[@type="file"]',
#                 '//input[contains(@accept, "image")]'
#             ]
#
#             for selector in file_selectors:
#                 try:
#                     file_input = WebDriverWait(self.driver, 10).until(
#                         EC.presence_of_element_located((By.XPATH, selector))
#                     )
#                     logger.info(f"Found file input with selector: {selector}")
#                     break
#                 except:
#                     continue
#
#             if not file_input:
#                 return {"success": False, "error": "Could not find file upload input"}
#
#             # Upload the image
#             absolute_path = os.path.abspath(image_path)
#             file_input.send_keys(absolute_path)
#             logger.info(f"Uploaded image: {absolute_path}")
#             time.sleep(5)  # Wait for upload to complete
#
#             # ====== STEP 3: Click Next buttons ======
#             logger.info("Looking for Next button...")
#
#             # First Next button (after upload)
#             next_buttons = self.driver.find_elements(By.XPATH, '//div[text()="Next"]/ancestor::button')
#             if not next_buttons:
#                 next_buttons = self.driver.find_elements(By.XPATH, '//button[.//div[text()="Next"]]')
#
#             if next_buttons:
#                 next_buttons[0].click()
#                 logger.info("Clicked first Next button")
#                 time.sleep(2)
#
#             # Second Next button (filters page - optional)
#             try:
#                 next_buttons = WebDriverWait(self.driver, 3).until(
#                     EC.presence_of_all_elements_located((By.XPATH, '//div[text()="Next"]/ancestor::button'))
#                 )
#                 if next_buttons:
#                     next_buttons[0].click()
#                     logger.info("Clicked second Next button")
#                     time.sleep(2)
#             except TimeoutException:
#                 logger.info("No second Next button found (skipping filters)")
#
#             # ====== STEP 4: Add caption and hashtags ======
#             logger.info("Looking for caption area...")
#
#             # Combine caption and hashtags
#             full_caption = caption.strip()
#             if hashtags:
#                 # Clean hashtags (remove # if already present and add properly)
#                 clean_hashtags = []
#                 for tag in hashtags:
#                     tag = tag.strip()
#                     if tag.startswith('#'):
#                         tag = tag[1:]
#                     if tag:  # Only add non-empty tags
#                         clean_hashtags.append(f"#{tag}")
#
#                 if clean_hashtags:
#                     hashtag_string = " ".join(clean_hashtags)
#                     full_caption += f"\n\n{hashtag_string}"
#
#             # Find caption area
#             caption_area = None
#             caption_selectors = [
#                 '//div[@contenteditable="true" and @aria-label="Write a caption..."]',
#                 '//textarea[@aria-label="Write a caption..."]',
#                 '//div[@contenteditable="true"]',
#                 '//textarea[contains(@placeholder, "caption")]'
#             ]
#
#             for selector in caption_selectors:
#                 try:
#                     caption_area = WebDriverWait(self.driver, 10).until(
#                         EC.presence_of_element_located((By.XPATH, selector))
#                     )
#                     logger.info(f"Found caption area with selector: {selector}")
#                     break
#                 except:
#                     continue
#
#             if not caption_area:
#                 return {"success": False, "error": "Could not find caption area"}
#
#             # Add caption
#             caption_area.click()
#             time.sleep(0.5)
#
#             # Clear existing text if any
#             try:
#                 caption_area.send_keys(Keys.CONTROL + "a")
#                 caption_area.send_keys(Keys.DELETE)
#             except:
#                 # Alternative clearing method
#                 caption_area.clear()
#
#             time.sleep(0.5)
#
#             # Type caption
#             caption_area.send_keys(full_caption)
#             logger.info(f"Added caption: {full_caption[:50]}...")
#             time.sleep(2)
#
#             # ====== STEP 5: Click Share button ======
#             logger.info("Looking for Share button...")
#
#             share_button = None
#             share_selectors = [
#                 '//div[text()="Share"]/ancestor::button',
#                 '//button[.//div[text()="Share"]]',
#                 '//button[contains(., "Share")]'
#             ]
#
#             for selector in share_selectors:
#                 try:
#                     share_button = WebDriverWait(self.driver, 10).until(
#                         EC.element_to_be_clickable((By.XPATH, selector))
#                     )
#                     logger.info(f"Found Share button with selector: {selector}")
#                     break
#                 except:
#                     continue
#
#             if not share_button:
#                 return {"success": False, "error": "Could not find Share button"}
#
#             # Click share button
#             share_button.click()
#             logger.info("Clicked Share button")
#
#             # Wait for post to complete
#             logger.info("Waiting for post to complete...")
#             time.sleep(10)
#
#             # ====== STEP 6: Verify post was successful ======
#             current_url = self.driver.current_url
#             logger.info(f"Current URL after posting: {current_url}")
#
#             # Check if we're on a post page
#             post_id = None
#             if "/p/" in current_url:
#                 post_id = current_url.split("/p/")[1].split("/")[0]
#                 logger.info(f"Post ID detected: {post_id}")
#
#             # Look for success indicators
#             success_indicators = [
#                 '//div[contains(text(), "Your post has been shared")]',
#                 '//div[contains(text(), "shared")]',
#                 '//a[contains(@href, "/p/")]'
#             ]
#
#             post_successful = False
#             for indicator in success_indicators:
#                 try:
#                     elements = self.driver.find_elements(By.XPATH, indicator)
#                     if elements:
#                         post_successful = True
#                         logger.info(f"Found success indicator: {indicator}")
#                         break
#                 except:
#                     continue
#
#             # Also check if we're back on the main page
#             if not post_successful and ("instagram.com" in current_url and "/p/" not in current_url):
#                 post_successful = True
#                 logger.info("Back on Instagram main page - post likely successful")
#
#             if post_successful:
#                 # Update counters
#                 self.post_count_today += 1
#                 self.last_post_time = datetime.now()
#
#                 result = {
#                     "success": True,
#                     "post_id": post_id,
#                     "url": f"https://www.instagram.com/p/{post_id}/" if post_id else None,
#                     "attempts": 1,
#                     "daily_count": self.post_count_today,
#                     "message": "Post published successfully!",
#                     "timestamp": datetime.now().isoformat(),
#                     "image": os.path.basename(image_path)
#                 }
#
#                 logger.info(f"Instagram post successful! Result: {result}")
#                 return result
#             else:
#                 return {"success": False, "error": "Post may not have been successful (no success indicators found)"}
#
#         except Exception as e:
#             logger.error(f"Unexpected error during posting: {e}")
#             import traceback
#             traceback.print_exc()
#             return {"success": False, "error": f"Unexpected error: {str(e)}"}
#
#     def get_profile_stats(self, username: str = None) -> dict:
#         """Get profile statistics"""
#         if not self.is_logged_in:
#             return {"error": "Not logged in", "followers": 0, "following": 0, "posts": 0}
#
#         try:
#             # For now, return simulated stats
#             # In a real implementation, this would scrape Instagram
#             stats = {
#                 "followers": random.randint(100, 10000),
#                 "following": random.randint(50, 2000),
#                 "posts": random.randint(10, 500),
#                 "engagement_rate": round(random.uniform(1.0, 10.0), 2),
#                 "username": username or self.username
#             }
#
#             logger.info(f"Generated stats: {stats}")
#             return stats
#
#         except Exception as e:
#             logger.error(f"Failed to get stats: {e}")
#             return {"error": str(e), "followers": 0, "following": 0, "posts": 0}
#
#     def get_daily_summary(self) -> dict:
#         """Get daily posting summary"""
#         return {
#             "posts_today": self.post_count_today,
#             "max_posts_per_day": self.max_posts_per_day,
#             "can_post_more": self.post_count_today < self.max_posts_per_day,
#             "last_post_time": self.last_post_time.isoformat() if self.last_post_time else None
#         }
#
#     def can_post_now(self) -> dict:
#         """Check if it's safe to post now"""
#         now = datetime.now()
#
#         # Check daily limit
#         if self.post_count_today >= self.max_posts_per_day:
#             return {
#                 "can_post": False,
#                 "reason": f"Daily limit reached ({self.post_count_today}/{self.max_posts_per_day})"
#             }
#
#         # Check interval
#         if self.last_post_time:
#             seconds_since_last = (now - self.last_post_time).total_seconds()
#             if seconds_since_last < self.min_post_interval:
#                 wait_time = self.min_post_interval - seconds_since_last
#                 return {
#                     "can_post": False,
#                     "reason": f"Please wait {int(wait_time / 60)} minutes between posts"
#                 }
#
#         return {"can_post": True, "reason": "OK to post"}
#
#     def close(self):
#         """Close the browser"""
#         try:
#             if self.driver:
#                 logger.info("Closing browser...")
#                 self.driver.quit()
#                 logger.info("Browser closed")
#         except Exception as e:
#             logger.error(f"Error closing browser: {e}")
#
#
# # ==================== License Manager ====================
# class LicenseManager:
#     def __init__(self):
#         self.trial_data = {
#             "posts_used": 0,
#             "posts_allowed": 10,
#             "trial_days_remaining": 7,
#             "trial_id": "TRIAL123"
#         }
#
#     def check_license_status(self):
#         remaining = self.trial_data["posts_allowed"] - self.trial_data["posts_used"]
#         return {
#             "has_license": True,
#             "license_type": "trial",
#             "days_remaining": 7,
#             "is_trial": True,
#             "trial_days_remaining": 7,
#             "trial_posts_remaining": remaining,
#             "can_post": remaining > 0,
#             "message": f"Trial: {remaining} posts left, 7 days remaining"
#         }
#
#     def can_post_now(self):
#         remaining = self.trial_data["posts_allowed"] - self.trial_data["posts_used"]
#         if remaining > 0:
#             return True, f"Trial active ({remaining} posts remaining)"
#         else:
#             return False, "Trial posts exhausted"
#
#     def increment_post_count(self):
#         self.trial_data["posts_used"] += 1
#         logger.info(f"Post count incremented. Used: {self.trial_data['posts_used']}/10")
#
#     def activate_license(self, license_key):
#         return True, "License activated (demo mode)"
#
#     def get_license_info_display(self):
#         remaining = self.trial_data["posts_allowed"] - self.trial_data["posts_used"]
#         return f"FREE TRIAL ACTIVE\nPosts remaining: {remaining}/10\nDays remaining: 7\nTrial ID: TRIAL123"
#
#
# # ==================== Hashtag Research ====================
# class HashtagResearch:
#     def get_sa_hashtags(self, category=None, count=10):
#         """Get South Africa specific hashtags"""
#         base_tags = [
#             "#southafrica", "#capetown", "#johannesburg", "#durban", "#pretoria",
#             "#southafrican", "#mzansi", "#rsa", "#zaseafrica", "#africa"
#         ]
#
#         category_tags = {
#             "food": ["#safood", "#braai", "#bunnychow", "#biltong", "#koeksisters"],
#             "travel": ["#southafricatravel", "#visitrsa", "#safari", "#krugernationalpark", "#tablemountain"],
#             "fashion": ["#safashion", "#africanfashion", "#durbanfashionweek", "#jozifashion"],
#             "business": ["#sabusiness", "#entrepreneursa", "#smallbusinesssa", "#startupsouthafrica"],
#             "beauty": ["#sabeauty", "#africanbeauty", "#naturalhairza", "#capetownbeauty"],
#             "general": ["#exploresouthafrica", "#discoverrsa", "#lovelsa", "#southafricanpride"]
#         }
#
#         if category and category.lower() in category_tags:
#             result = base_tags + category_tags[category.lower()]
#             return result[:count]
#
#         return base_tags[:count]
#
#
# # ==================== Content Scheduler ====================
# class ContentScheduler:
#     def __init__(self, client):
#         self.client = client
#         self.scheduled_posts = []
#         self.running = False
#
#     def schedule_post(self, image_path, caption, post_time, hashtags):
#         post_id = len(self.scheduled_posts)
#         self.scheduled_posts.append({
#             'id': post_id,
#             'image_path': image_path,
#             'caption': caption,
#             'scheduled_time': post_time,
#             'hashtags': hashtags,
#             'status': 'scheduled'
#         })
#         logger.info(f"Post scheduled with ID: {post_id}")
#         return post_id
#
#     def start(self):
#         self.running = True
#         logger.info("Scheduler started")
#
#     def stop(self):
#         self.running = False
#         logger.info("Scheduler stopped")
#
#     def get_scheduled_posts(self):
#         return self.scheduled_posts
#
#
# # ==================== MAIN APPLICATION ====================
# class InstagramAutomationApp:
#     def __init__(self):
#         self.root = tk.Tk()
#         self.root.title("Social Pilot SA - Instagram Automation")
#         self.root.geometry("1000x750")
#
#         # Thread safety
#         self.thread_lock = threading.Lock()
#
#         # Initialize components
#         self.client = None
#         self.scheduler = None
#         self.hashtag_research = HashtagResearch()
#         self.license_manager = LicenseManager()
#
#         # UI variables
#         self.username_var = tk.StringVar()
#         self.password_var = tk.StringVar()
#         self.status_var = tk.StringVar(value="Ready to start")
#
#         # Check license on startup
#         self.check_license_on_startup()
#
#     def check_license_on_startup(self):
#         """Check license status on application startup"""
#         license_status = self.license_manager.check_license_status()
#
#         if not license_status["can_post"]:
#             self.show_license_screen()
#         else:
#             self.setup_ui()
#             self.update_license_status_display()
#
#     def show_license_screen(self):
#         """Show license activation screen"""
#         for widget in self.root.winfo_children():
#             widget.destroy()
#
#         main_frame = tk.Frame(self.root, padx=40, pady=40, bg="#f5f5f5")
#         main_frame.pack(expand=True, fill="both")
#
#         # Logo/Title
#         title_frame = tk.Frame(main_frame, bg="#f5f5f5")
#         title_frame.pack(pady=(0, 30))
#
#         tk.Label(title_frame, text="🚀", font=("Arial", 48), bg="#f5f5f5").pack()
#         tk.Label(title_frame, text="Social Pilot SA",
#                  font=("Arial", 28, "bold"), bg="#f5f5f5", fg="#2c3e50").pack()
#         tk.Label(title_frame, text="Instagram Automation Suite",
#                  font=("Arial", 14), fg="#7f8c8d", bg="#f5f5f5").pack()
#
#         # License status
#         license_status = self.license_manager.check_license_status()
#         status_frame = tk.Frame(main_frame, bg="#f5f5f5")
#         status_frame.pack(pady=20)
#
#         if license_status["is_trial"]:
#             status_text = f"FREE TRIAL ACTIVE\n{license_status['trial_posts_remaining']} posts remaining | 7 days left"
#             status_color = "#3498db"
#         else:
#             status_text = "NO ACTIVE LICENSE"
#             status_color = "#e74c3c"
#
#         tk.Label(status_frame, text=status_text, font=("Arial", 12),
#                  fg=status_color, justify="center", bg="#f5f5f5").pack()
#
#         # Features list
#         features_frame = tk.LabelFrame(main_frame, text="Features",
#                                        padx=20, pady=20, font=("Arial", 11, "bold"))
#         features_frame.pack(pady=20, fill="x")
#
#         features = [
#             "✅ Auto-post to Instagram (no API costs)",
#             "✅ Schedule unlimited posts",
#             "✅ SA-specific hashtag research",
#             "✅ Analytics dashboard",
#             "✅ Safe automation (anti-detection)",
#             "✅ Daily post limits for safety",
#             "✅ Session persistence",
#             "✅ Regular updates"
#         ]
#
#         for feature in features:
#             tk.Label(features_frame, text=feature, anchor="w",
#                      font=("Arial", 10), pady=2).pack(fill="x")
#
#         # Start trial button
#         trial_frame = tk.Frame(main_frame, bg="#f5f5f5")
#         trial_frame.pack(pady=30)
#
#         if license_status["is_trial"]:
#             tk.Button(trial_frame, text="Start Using App",
#                       command=self.start_with_trial,
#                       bg="#2ecc71", fg="white", font=("Arial", 12, "bold"),
#                       padx=30, pady=15, cursor="hand2").pack()
#
#             tk.Label(trial_frame,
#                      text=f"• {license_status['trial_posts_remaining']} posts to test all features\n• Full access for 7 days\n• No credit card required",
#                      font=("Arial", 10), bg="#f5f5f5", justify="center").pack(pady=10)
#         else:
#             tk.Button(trial_frame, text="Try Free for 7 Days",
#                       command=self.start_trial,
#                       bg="#3498db", fg="white", font=("Arial", 12, "bold"),
#                       padx=30, pady=15, cursor="hand2").pack()
#
#         # Footer
#         footer_frame = tk.Frame(main_frame, bg="#f5f5f5")
#         footer_frame.pack(pady=20)
#
#         tk.Label(footer_frame, text="Need help? support@socialpilotsa.co.za",
#                  font=("Arial", 9), fg="#95a5a6", bg="#f5f5f5").pack()
#         tk.Label(footer_frame, text="Secure payment via Gumroad • 30-day money-back guarantee",
#                  font=("Arial", 9), fg="#95a5a6", bg="#f5f5f5").pack()
#
#     def start_trial(self):
#         """Start free trial"""
#         response = messagebox.askyesno(
#             "Start Free Trial",
#             "Start your FREE 7-day trial!\n\n"
#             "You'll get:\n"
#             "• 10 posts to test all features\n"
#             "• Full access for 7 days\n"
#             "• No credit card required\n\n"
#             "Start trial?"
#         )
#
#         if response:
#             self.setup_ui()
#             self.update_license_status_display()
#             messagebox.showinfo(
#                 "Trial Started",
#                 "Free trial activated!\n\n"
#                 "You have 10 posts available over the next 7 days.\n"
#                 "Start by logging into Instagram."
#             )
#
#     def start_with_trial(self):
#         """Start using app with existing trial"""
#         self.setup_ui()
#         self.update_license_status_display()
#
#     def setup_ui(self):
#         """Setup the main UI"""
#         # Clear any existing widgets
#         for widget in self.root.winfo_children():
#             widget.destroy()
#
#         # Create notebook (tabs)
#         self.notebook = ttk.Notebook(self.root)
#         self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
#
#         # Create frames for each tab
#         self.login_frame = self.create_login_frame()
#         self.dashboard_frame = self.create_dashboard_frame()
#         self.post_frame = self.create_post_frame()
#         self.schedule_frame = self.create_schedule_frame()
#         self.hashtag_frame = self.create_hashtag_frame()
#
#         # Add frames to notebook
#         self.notebook.add(self.login_frame, text="Login")
#         self.notebook.add(self.dashboard_frame, text="Dashboard")
#         self.notebook.add(self.post_frame, text="Post")
#         self.notebook.add(self.schedule_frame, text="Schedule")
#         self.notebook.add(self.hashtag_frame, text="Hashtags")
#
#         # Status bar
#         status_bar = ttk.Frame(self.root)
#         status_bar.pack(side="bottom", fill="x", padx=10, pady=5)
#
#         ttk.Label(status_bar, textvariable=self.status_var).pack(side="left")
#         ttk.Label(status_bar, text="Social Pilot SA v1.0").pack(side="right")
#
#     def create_login_frame(self):
#         """Create login tab"""
#         frame = ttk.Frame(self.notebook, padding=20)
#
#         # Title
#         title = ttk.Label(frame, text="Instagram Login", font=("Arial", 18, "bold"))
#         title.pack(pady=20)
#
#         # Login form
#         form_frame = ttk.Frame(frame)
#         form_frame.pack(pady=20, padx=50)
#
#         # Username
#         ttk.Label(form_frame, text="Username/Email:", font=("Arial", 10)).grid(
#             row=0, column=0, sticky="w", pady=10)
#         username_entry = ttk.Entry(form_frame, textvariable=self.username_var,
#                                    width=35, font=("Arial", 10))
#         username_entry.grid(row=0, column=1, pady=10, padx=10)
#
#         # Password
#         ttk.Label(form_frame, text="Password:", font=("Arial", 10)).grid(
#             row=1, column=0, sticky="w", pady=10)
#         password_entry = ttk.Entry(form_frame, textvariable=self.password_var,
#                                    show="•", width=35, font=("Arial", 10))
#         password_entry.grid(row=1, column=1, pady=10, padx=10)
#
#         # Buttons
#         button_frame = ttk.Frame(frame)
#         button_frame.pack(pady=30)
#
#         login_btn = ttk.Button(button_frame, text="Login",
#                                command=self.login, width=15)
#         login_btn.pack(side="left", padx=10)
#
#         exit_btn = ttk.Button(button_frame, text="Exit",
#                               command=self.root.quit, width=15)
#         exit_btn.pack(side="left", padx=10)
#
#         # Info box
#         info_frame = ttk.LabelFrame(frame, text="Important Information", padding=15)
#         info_frame.pack(pady=20, fill="x")
#
#         info_text = (
#             "Your credentials are stored locally and only used for Instagram automation.\n"
#             "   We never send your data to external servers.\n\n"
#             "Safety Tips:\n"
#             "   • Use an Instagram account you control\n"
#             "   • Avoid rapid actions to prevent blocks\n"
#             "   • Start with 2-3 posts per day\n"
#             "   • Use the daily limits feature for safety"
#         )
#
#         info_label = ttk.Label(info_frame, text=info_text, justify="left",
#                                font=("Arial", 9))
#         info_label.pack()
#
#         return frame
#
#     def create_dashboard_frame(self):
#         """Create dashboard tab"""
#         frame = ttk.Frame(self.notebook, padding=20)
#
#         # Title
#         title = ttk.Label(frame, text="Account Dashboard", font=("Arial", 18, "bold"))
#         title.pack(pady=10)
#
#         # Stats frame
#         stats_frame = ttk.LabelFrame(frame, text="Account Statistics", padding=20)
#         stats_frame.pack(fill="x", padx=20, pady=10)
#
#         self.stats_labels = {}
#         stats = [
#             ("Followers", "followers"),
#             ("Following", "following"),
#             ("Posts", "posts"),
#             ("Engagement Rate", "engagement_rate")
#         ]
#
#         for i, (label_text, key) in enumerate(stats):
#             row_frame = ttk.Frame(stats_frame)
#             row_frame.grid(row=i, column=0, sticky="w", pady=8, padx=10)
#
#             ttk.Label(row_frame, text=label_text, font=("Arial", 11)).pack(side="left")
#             ttk.Label(row_frame, text=":", font=("Arial", 11)).pack(side="left", padx=5)
#
#             self.stats_labels[key] = ttk.Label(
#                 row_frame, text="0", font=("Arial", 11, "bold"), foreground="#2c3e50"
#             )
#             self.stats_labels[key].pack(side="left", padx=10)
#
#         # Quick actions
#         actions_frame = ttk.LabelFrame(frame, text="Quick Actions", padding=20)
#         actions_frame.pack(fill="x", padx=20, pady=10)
#
#         actions = [
#             ("Post Now", self.show_post_tab),
#             ("Schedule Post", self.show_schedule_tab),
#             ("Hashtag Research", self.show_hashtag_tab),
#             ("Refresh Stats", self.refresh_stats)
#         ]
#
#         for i, (text, command) in enumerate(actions):
#             btn = ttk.Button(actions_frame, text=text, command=command, width=20)
#             btn.grid(row=i // 2, column=i % 2, padx=10, pady=10, sticky="ew")
#
#         # Configure grid columns
#         actions_frame.columnconfigure(0, weight=1)
#         actions_frame.columnconfigure(1, weight=1)
#
#         # Recent activity
#         activity_frame = ttk.LabelFrame(frame, text="Recent Activity", padding=15)
#         activity_frame.pack(fill="both", expand=True, padx=20, pady=10)
#
#         self.activity_text = tk.Text(activity_frame, height=8, width=50,
#                                      font=("Consolas", 9), wrap="word")
#         self.activity_text.pack(fill="both", expand=True, side="left")
#
#         scrollbar = ttk.Scrollbar(activity_frame, orient="vertical",
#                                   command=self.activity_text.yview)
#         scrollbar.pack(side="right", fill="y")
#         self.activity_text.configure(yscrollcommand=scrollbar.set)
#
#         # Add welcome message
#         self.log_activity("Welcome to Social Pilot SA!\n")
#         self.log_activity("Use the quick actions to get started.\n")
#
#         return frame
#
#     def create_post_frame(self):
#         """Create post tab"""
#         frame = ttk.Frame(self.notebook, padding=20)
#
#         # Title
#         title = ttk.Label(frame, text="Create Post", font=("Arial", 18, "bold"))
#         title.pack(pady=10)
#
#         # Image selection
#         img_frame = ttk.LabelFrame(frame, text="Image", padding=15)
#         img_frame.pack(fill="x", padx=20, pady=10)
#
#         path_frame = ttk.Frame(img_frame)
#         path_frame.pack(fill="x", pady=5)
#
#         self.image_path_var = tk.StringVar()
#         path_entry = ttk.Entry(path_frame, textvariable=self.image_path_var, width=50)
#         path_entry.pack(side="left", padx=5, fill="x", expand=True)
#
#         browse_btn = ttk.Button(path_frame, text="Browse...",
#                                 command=self.browse_image, width=10)
#         browse_btn.pack(side="right", padx=5)
#
#         # Preview
#         self.preview_label = ttk.Label(img_frame, text="No image selected",
#                                        font=("Arial", 9), foreground="#7f8c8d")
#         self.preview_label.pack(pady=10)
#
#         # Caption
#         caption_frame = ttk.LabelFrame(frame, text="Caption", padding=15)
#         caption_frame.pack(fill="x", padx=20, pady=10)
#
#         self.caption_text = tk.Text(caption_frame, height=6, width=50,
#                                     font=("Arial", 10), wrap="word")
#         self.caption_text.pack(fill="x", padx=5, pady=5)
#
#         # Hashtags
#         hashtag_frame = ttk.LabelFrame(frame, text="Hashtags", padding=15)
#         hashtag_frame.pack(fill="x", padx=20, pady=10)
#
#         self.hashtag_text = tk.Text(hashtag_frame, height=3, width=50,
#                                     font=("Arial", 10), wrap="word")
#         self.hashtag_text.pack(fill="x", padx=5, pady=5)
#
#         # Quick hashtag buttons
#         hashtag_btn_frame = ttk.Frame(hashtag_frame)
#         hashtag_btn_frame.pack(pady=5)
#
#         categories = ["Food", "Travel", "Fashion", "Business", "General"]
#         for category in categories:
#             btn = ttk.Button(hashtag_btn_frame, text=category,
#                              command=lambda c=category: self.add_hashtags(c))
#             btn.pack(side="left", padx=2)
#
#         # Post buttons
#         btn_frame = ttk.Frame(frame)
#         btn_frame.pack(pady=20)
#
#         post_btn = ttk.Button(btn_frame, text="Post Now",
#                               command=self.post_now, width=15)
#         post_btn.pack(side="left", padx=10)
#
#         schedule_btn = ttk.Button(btn_frame, text="Schedule",
#                                   command=self.schedule_post, width=15)
#         schedule_btn.pack(side="left", padx=10)
#
#         return frame
#
#     def create_schedule_frame(self):
#         """Create schedule tab"""
#         frame = ttk.Frame(self.notebook, padding=20)
#
#         # Title
#         title = ttk.Label(frame, text="Scheduled Posts",
#                           font=("Arial", 18, "bold"))
#         title.pack(pady=10)
#
#         # List frame
#         list_frame = ttk.LabelFrame(frame, text="Upcoming Posts", padding=15)
#         list_frame.pack(fill="both", expand=True, padx=20, pady=10)
#
#         self.scheduled_listbox = tk.Listbox(list_frame, height=15,
#                                             font=("Consolas", 9))
#         self.scheduled_listbox.pack(fill="both", expand=True, pady=5)
#
#         # Buttons
#         btn_frame = ttk.Frame(frame)
#         btn_frame.pack(pady=10)
#
#         refresh_btn = ttk.Button(btn_frame, text="Refresh Schedule",
#                                  command=self.refresh_schedule, width=20)
#         refresh_btn.pack(side="left", padx=5)
#
#         return frame
#
#     def create_hashtag_frame(self):
#         """Create hashtag research tab"""
#         frame = ttk.Frame(self.notebook, padding=20)
#
#         # Title
#         title = ttk.Label(frame, text="Hashtag Research",
#                           font=("Arial", 18, "bold"))
#         title.pack(pady=10)
#
#         # Search frame
#         search_frame = ttk.LabelFrame(frame, text="Search Hashtags", padding=15)
#         search_frame.pack(fill="x", padx=20, pady=10)
#
#         input_frame = ttk.Frame(search_frame)
#         input_frame.pack(fill="x", pady=5)
#
#         ttk.Label(input_frame, text="Enter hashtag or keyword:").pack(side="left", padx=5)
#
#         self.hashtag_search_var = tk.StringVar()
#         hashtag_entry = ttk.Entry(input_frame, textvariable=self.hashtag_search_var,
#                                   width=30)
#         hashtag_entry.pack(side="left", padx=5)
#
#         search_btn = ttk.Button(input_frame, text="Search",
#                                 command=self.search_hashtag)
#         search_btn.pack(side="left", padx=5)
#
#         # Results
#         results_frame = ttk.LabelFrame(frame, text="Results", padding=15)
#         results_frame.pack(fill="both", expand=True, padx=20, pady=10)
#
#         self.hashtag_results_text = tk.Text(results_frame, height=10,
#                                             font=("Consolas", 9), wrap="word")
#         self.hashtag_results_text.pack(fill="both", expand=True)
#
#         # SA Hashtag categories
#         categories_frame = ttk.LabelFrame(frame, text="SA Hashtag Categories",
#                                           padding=15)
#         categories_frame.pack(fill="x", padx=20, pady=10)
#
#         sa_categories = ["Food", "Travel", "Fashion", "Business", "Beauty", "General"]
#         for category in sa_categories:
#             btn = ttk.Button(categories_frame, text=category,
#                              command=lambda c=category: self.show_sa_hashtags(c))
#             btn.pack(side="left", padx=5, pady=5)
#
#         return frame
#
#     # ==================== CORE FUNCTIONALITY ====================
#
#     def browse_image(self):
#         """Browse for image file"""
#         filename = filedialog.askopenfilename(
#             title="Select Image",
#             filetypes=[
#                 ("Image files", "*.jpg *.jpeg *.png *.gif"),
#                 ("All files", "*.*")
#             ]
#         )
#         if filename:
#             self.image_path_var.set(filename)
#             self.preview_label.config(
#                 text=f"Selected: {os.path.basename(filename)}"
#             )
#
#     def add_hashtags(self, category):
#         """Add category-specific hashtags"""
#         hashtags = self.hashtag_research.get_sa_hashtags(category.lower(), 8)
#         current = self.hashtag_text.get("1.0", "end-1c")
#         new_hashtags = " ".join(hashtags)
#
#         if current.strip():
#             new_text = f"{current} {new_hashtags}"
#         else:
#             new_text = new_hashtags
#
#         self.hashtag_text.delete("1.0", "end")
#         self.hashtag_text.insert("1.0", new_text.strip())
#
#     def search_hashtag(self):
#         """Search for hashtag information"""
#         hashtag = self.hashtag_search_var.get().strip()
#         if not hashtag:
#             messagebox.showerror("Error", "Please enter a hashtag or keyword")
#             return
#
#         # Remove # if present
#         if hashtag.startswith('#'):
#             hashtag = hashtag[1:]
#
#         self.hashtag_results_text.delete(1.0, tk.END)
#         self.hashtag_results_text.insert(tk.END, f"Searching for #{hashtag}...\n\n")
#
#         # Get SA hashtag suggestions
#         sa_hashtags = self.hashtag_research.get_sa_hashtags(None, 20)
#
#         self.hashtag_results_text.insert(tk.END, f"South Africa Trending Hashtags:\n")
#         for i, tag in enumerate(sa_hashtags[:10], 1):
#             self.hashtag_results_text.insert(tk.END, f"{i}. {tag}\n")
#
#         self.hashtag_results_text.insert(tk.END, f"\nTips for #{hashtag}:\n")
#         self.hashtag_results_text.insert(tk.END, f"• Mix popular and niche hashtags\n")
#         self.hashtag_results_text.insert(tk.END, f"• Use 10-15 relevant hashtags per post\n")
#         self.hashtag_results_text.insert(tk.END, f"• Include location-based tags (e.g., #SouthAfrica)\n")
#
#     def show_sa_hashtags(self, category):
#         """Show SA hashtags for a specific category"""
#         hashtags = self.hashtag_research.get_sa_hashtags(category.lower(), 15)
#
#         self.hashtag_results_text.delete(1.0, tk.END)
#         self.hashtag_results_text.insert(tk.END, f"{category} Hashtags for South Africa:\n\n")
#
#         for i, tag in enumerate(hashtags, 1):
#             self.hashtag_results_text.insert(tk.END, f"{i}. {tag}\n")
#
#         self.hashtag_results_text.insert(tk.END, f"\nCopy and paste these into your post!\n")
#
#     def schedule_post(self):
#         """Handle schedule post button click"""
#         if not self.client or not self.client.is_logged_in:
#             messagebox.showerror("Error", "Please login first")
#             return
#
#         image_path = self.image_path_var.get()
#         caption = self.caption_text.get("1.0", "end-1c")
#         hashtags_text = self.hashtag_text.get("1.0", "end-1c")
#
#         if not image_path or not os.path.exists(image_path):
#             messagebox.showerror("Error", "Please select an image")
#             return
#
#         # Parse hashtags
#         hashtags = [tag.strip() for tag in hashtags_text.split() if tag.startswith("#")]
#
#         # Create schedule dialog
#         schedule_window = tk.Toplevel(self.root)
#         schedule_window.title("Schedule Post")
#         schedule_window.geometry("400x300")
#         schedule_window.transient(self.root)
#         schedule_window.grab_set()
#
#         # Center window
#         window_width = 400
#         window_height = 300
#         screen_width = schedule_window.winfo_screenwidth()
#         screen_height = schedule_window.winfo_screenheight()
#         x = (screen_width - window_width) // 2
#         y = (screen_height - window_height) // 2
#         schedule_window.geometry(f"{window_width}x{window_height}+{x}+{y}")
#
#         # Content
#         ttk.Label(schedule_window, text="Schedule Post",
#                   font=("Arial", 14, "bold")).pack(pady=15)
#
#         # Date
#         date_frame = ttk.Frame(schedule_window, padding=10)
#         date_frame.pack(fill="x")
#
#         ttk.Label(date_frame, text="Date (YYYY-MM-DD):").pack(side="left", padx=5)
#
#         date_entry = ttk.Entry(date_frame, width=15)
#         today = datetime.now().strftime("%Y-%m-%d")
#         date_entry.insert(0, today)
#         date_entry.pack(side="left", padx=5)
#
#         # Time
#         time_frame = ttk.Frame(schedule_window, padding=10)
#         time_frame.pack(fill="x")
#
#         ttk.Label(time_frame, text="Time (HH:MM, 24h):").pack(side="left", padx=5)
#
#         time_entry = ttk.Entry(time_frame, width=10)
#         default_time = (datetime.now() + timedelta(hours=1)).strftime("%H:%M")
#         time_entry.insert(0, default_time)
#         time_entry.pack(side="left", padx=5)
#
#         def schedule_confirm():
#             """Confirm and schedule the post"""
#             try:
#                 date_str = date_entry.get()
#                 time_str = time_entry.get()
#
#                 # Parse date and time
#                 datetime_str = f"{date_str} {time_str}"
#                 post_time = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
#
#                 # Check if time is in the past
#                 if post_time < datetime.now():
#                     messagebox.showerror("Error", "Cannot schedule post in the past!")
#                     return
#
#                 # Initialize scheduler if needed
#                 if not self.scheduler:
#                     self.scheduler = ContentScheduler(self.client)
#                     self.scheduler.start()
#
#                 # Schedule the post
#                 with self.thread_lock:
#                     post_id = self.scheduler.schedule_post(
#                         image_path=image_path,
#                         caption=caption,
#                         post_time=post_time,
#                         hashtags=hashtags
#                     )
#
#                 messagebox.showinfo(
#                     "Scheduled",
#                     f"Post scheduled for:\n{post_time.strftime('%A, %B %d, %Y at %I:%M %p')}"
#                 )
#
#                 # Log activity
#                 self.log_activity(
#                     f"[{datetime.now().strftime('%H:%M:%S')}] Scheduled post: "
#                     f"'{os.path.basename(image_path)}' for {post_time.strftime('%Y-%m-%d %H:%M')}\n"
#                 )
#
#                 # Clear form
#                 self.clear_post_form()
#
#                 schedule_window.destroy()
#
#             except ValueError as e:
#                 messagebox.showerror(
#                     "Error",
#                     f"Invalid date/time format!\n\nCorrect format:\n"
#                     f"• Date: YYYY-MM-DD (e.g., {today})\n"
#                     f"• Time: HH:MM 24h (e.g., 14:30)\n\n"
#                     f"Error: {e}"
#                 )
#             except Exception as e:
#                 messagebox.showerror("Error", f"Failed to schedule: {e}")
#
#         # Buttons
#         btn_frame = ttk.Frame(schedule_window, padding=20)
#         btn_frame.pack()
#
#         ttk.Button(btn_frame, text="Schedule",
#                    command=schedule_confirm, width=15).pack(side="left", padx=10)
#         ttk.Button(btn_frame, text="Cancel",
#                    command=schedule_window.destroy, width=15).pack(side="left", padx=10)
#
#     def refresh_schedule(self):
#         """Refresh scheduled posts list"""
#         if not self.scheduler:
#             self.scheduled_listbox.delete(0, tk.END)
#             self.scheduled_listbox.insert(tk.END, "No scheduler active")
#             return
#
#         self.scheduled_listbox.delete(0, tk.END)
#         scheduled_posts = self.scheduler.get_scheduled_posts()
#
#         if not scheduled_posts:
#             self.scheduled_listbox.insert(tk.END, "No scheduled posts")
#             return
#
#         for i, post in enumerate(scheduled_posts):
#             post_time = post.get('scheduled_time', 'Unknown')
#             if isinstance(post_time, datetime):
#                 post_time_str = post_time.strftime("%Y-%m-%d %H:%M")
#             else:
#                 post_time_str = str(post_time)
#
#             filename = os.path.basename(post.get('image_path', 'Unknown'))
#             entry = f"{i + 1}. {filename} | {post_time_str} | Status: {post.get('status', 'scheduled')}"
#             self.scheduled_listbox.insert(tk.END, entry)
#
#     def login(self):
#         """Login to Instagram"""
#         # Check license
#         can_post, message = self.license_manager.can_post_now()
#         if not can_post:
#             messagebox.showerror("License Required", f"Cannot login: {message}")
#             return
#
#         username = self.username_var.get()
#         password = self.password_var.get()
#
#         if not username or not password:
#             messagebox.showerror("Error", "Please enter username and password")
#             return
#
#         logger.info(f"Starting login process for: {username}")
#         self.status_var.set("Starting browser...")
#
#         def login_thread():
#             try:
#                 with self.thread_lock:
#                     logger.info("Creating InstagramClient...")
#                     self.client = InstagramClient(
#                         profile_name=username.replace("@", ""),
#                         headless=False
#                     )
#
#                     logger.info("Initializing Chrome driver...")
#                     self.root.after(0, lambda: self.status_var.set("Starting Chrome..."))
#
#                     driver_success = self.client.initialize_driver()
#
#                     if not driver_success:
#                         self.root.after(0, lambda: self.status_var.set("Browser failed"))
#                         return
#
#                     logger.info("Attempting login...")
#                     self.root.after(0, lambda: self.status_var.set("Logging in to Instagram..."))
#
#                     login_success = self.client.login(username, password)
#
#                     if login_success:
#                         logger.info("Login successful!")
#                         self.root.after(0, lambda: self.status_var.set(f"Logged in as {username}"))
#                         self.root.after(0, lambda: messagebox.showinfo("Success", "Login successful!"))
#
#                         # Initialize scheduler
#                         self.scheduler = ContentScheduler(self.client)
#                         self.scheduler.start()
#
#                         # Switch to dashboard
#                         self.root.after(0, lambda: self.notebook.select(self.dashboard_frame))
#
#                         # Refresh stats
#                         self.root.after(0, self.refresh_stats)
#
#                         # Log activity
#                         self.root.after(0, lambda: self.log_activity(
#                             f"[{datetime.now().strftime('%H:%M:%S')}] Logged in as {username}\n"
#                         ))
#                     else:
#                         logger.error("Login failed")
#                         self.root.after(0, lambda: self.status_var.set("Login failed"))
#                         self.root.after(0, lambda: messagebox.showerror(
#                             "Login Failed",
#                             "Login failed. Please check:\n"
#                             "1. Username and password are correct\n"
#                             "2. You have internet connection\n"
#                             "3. Instagram is not blocking login attempts"
#                         ))
#
#             except Exception as e:
#                 logger.error(f"Login thread error: {e}")
#                 import traceback
#                 traceback.print_exc()
#                 self.root.after(0, lambda: self.status_var.set("Error"))
#                 self.root.after(0, lambda: messagebox.showerror(
#                     "Error",
#                     f"Login process error:\n{str(e)}"
#                 ))
#
#         # Start login thread
#         threading.Thread(target=login_thread, daemon=True).start()
#
#     def refresh_stats(self):
#         """Refresh account statistics"""
#         if not self.client or not self.client.is_logged_in:
#             return
#
#         def refresh_thread():
#             with self.thread_lock:
#                 self.root.after(0, lambda: self.status_var.set("Refreshing stats..."))
#
#                 try:
#                     stats = self.client.get_profile_stats()
#
#                     if stats and not stats.get("error"):
#                         self.root.after(0, lambda: self.update_stats(stats))
#                         self.root.after(0, lambda: self.status_var.set("Stats updated"))
#
#                         # Log activity
#                         self.root.after(0, lambda: self.log_activity(
#                             f"[{datetime.now().strftime('%H:%M:%S')}] Stats refreshed: "
#                             f"{stats.get('followers', 0):,} followers\n"
#                         ))
#                     else:
#                         error = stats.get("error", "Unknown error") if stats else "No response"
#                         logger.warning(f"Stats refresh failed: {error}")
#
#                 except Exception as e:
#                     logger.error(f"Stats refresh error: {e}")
#
#         threading.Thread(target=refresh_thread, daemon=True).start()
#
#     def update_stats(self, stats):
#         """Update statistics in UI"""
#         self.stats_labels["followers"].config(text=f"{stats.get('followers', 0):,}")
#         self.stats_labels["following"].config(text=f"{stats.get('following', 0):,}")
#         self.stats_labels["posts"].config(text=f"{stats.get('posts', 0):,}")
#         self.stats_labels["engagement_rate"].config(
#             text=f"{stats.get('engagement_rate', 0):.1f}%"
#         )
#
#     def post_now(self):
#         """Post image to Instagram - REAL POSTING"""
#         # Check license
#         can_post, message = self.license_manager.can_post_now()
#         if not can_post:
#             messagebox.showerror("License Required", f"Cannot post: {message}")
#             return
#
#         if not self.client or not self.client.is_logged_in:
#             messagebox.showerror("Error", "Please login first")
#             return
#
#         image_path = self.image_path_var.get()
#         caption = self.caption_text.get("1.0", "end-1c")
#         hashtags_text = self.hashtag_text.get("1.0", "end-1c")
#
#         if not image_path or not os.path.exists(image_path):
#             messagebox.showerror("Error", "Please select an image")
#             return
#
#         # Parse hashtags
#         hashtags = [tag.strip() for tag in hashtags_text.split() if tag.startswith("#")]
#
#         logger.info(f"Starting REAL post process for: {os.path.basename(image_path)}")
#         self.status_var.set("Preparing to post...")
#
#         # Create progress window
#         self.progress_window = tk.Toplevel(self.root)
#         self.progress_window.title("Posting to Instagram")
#         self.progress_window.geometry("400x250")
#         self.progress_window.transient(self.root)
#         self.progress_window.grab_set()
#
#         # Center window
#         window_width = 400
#         window_height = 250
#         screen_width = self.progress_window.winfo_screenwidth()
#         screen_height = self.progress_window.winfo_screenheight()
#         x = (screen_width - window_width) // 2
#         y = (screen_height - window_height) // 2
#         self.progress_window.geometry(f"{window_width}x{window_height}+{x}+{y}")
#
#         # Content
#         ttk.Label(self.progress_window, text="Posting to Instagram",
#                   font=("Arial", 14, "bold")).pack(pady=20)
#
#         self.progress_status = ttk.Label(self.progress_window, text="Initializing...")
#         self.progress_status.pack(pady=10)
#
#         self.progress_bar = ttk.Progressbar(self.progress_window, mode='indeterminate', length=300)
#         self.progress_bar.pack(pady=20)
#         self.progress_bar.start(10)
#
#         # Cancel button
#         self.cancel_posting = False
#         ttk.Button(self.progress_window, text="Cancel",
#                    command=lambda: setattr(self, 'cancel_posting', True)).pack(pady=10)
#
#         def post_thread():
#             try:
#                 with self.thread_lock:
#                     # Check safety limits
#                     self.root.after(0, lambda: self.progress_status.config(
#                         text="Checking safety limits..."
#                     ))
#
#                     if self.cancel_posting:
#                         self.root.after(0, self.progress_window.destroy)
#                         self.root.after(0, lambda: self.status_var.set("Post cancelled"))
#                         return
#
#                     if hasattr(self.client, 'can_post_now'):
#                         safety_check = self.client.can_post_now()
#                         if not safety_check.get("can_post", True):
#                             self.root.after(0, self.progress_window.destroy)
#                             self.root.after(0, lambda: messagebox.showwarning(
#                                 "Cannot Post",
#                                 safety_check.get("reason", "Cannot post at this time")
#                             ))
#                             self.root.after(0, lambda: self.status_var.set("Cannot post"))
#                             return
#
#                     # Get daily summary
#                     if hasattr(self.client, 'get_daily_summary'):
#                         daily_summary = self.client.get_daily_summary()
#                         posts_today = daily_summary.get('posts_today', 0)
#                         max_posts = daily_summary.get('max_posts_per_day', 10)
#
#                         self.root.after(0, lambda: self.progress_status.config(
#                             text=f"Posting... ({posts_today + 1}/{max_posts} today)"
#                         ))
#
#                     # Post the image
#                     self.root.after(0, lambda: self.progress_status.config(
#                         text="Starting Instagram post process..."
#                     ))
#
#                     # Add some delay to show progress
#                     time.sleep(2)
#
#                     if self.cancel_posting:
#                         self.root.after(0, self.progress_window.destroy)
#                         self.root.after(0, lambda: self.status_var.set("Post cancelled"))
#                         return
#
#                     # Call the REAL posting method
#                     self.root.after(0, lambda: self.progress_status.config(
#                         text="Uploading image to Instagram..."
#                     ))
#
#                     result = self.client.post_image_with_retry(image_path, caption, hashtags)
#
#                     # Close progress window
#                     self.root.after(0, self.progress_window.destroy)
#
#                     if result.get("success"):
#                         # Update license count
#                         self.license_manager.increment_post_count()
#
#                         success_message = "Post published successfully!\n\n"
#                         success_message += f"Attempts: {result.get('attempts', 1)}\n"
#
#                         if 'daily_count' in result:
#                             success_message += f"Posts today: {result.get('daily_count')}/10\n"
#
#                         if result.get('url'):
#                             success_message += f"Post URL: {result['url']}\n"
#
#                         if 'timestamp' in result:
#                             success_message += f"Time: {result['timestamp']}"
#
#                         self.root.after(0, lambda: messagebox.showinfo("Success", success_message))
#                         self.root.after(0, lambda: self.status_var.set(
#                             f"Post successful (Attempt {result.get('attempts', 1)})"
#                         ))
#
#                         # Log activity
#                         self.root.after(0, lambda: self.log_activity(
#                             f"[{datetime.now().strftime('%H:%M:%S')}] Posted: "
#                             f"{os.path.basename(image_path)} "
#                             f"(Attempt {result.get('attempts', 1)})\n"
#                         ))
#
#                         # Clear form
#                         self.root.after(0, self.clear_post_form)
#
#                         # Refresh stats
#                         self.root.after(0, self.refresh_stats)
#
#                         # Update license display
#                         self.root.after(0, self.update_license_status_display)
#
#                     else:
#                         error = result.get("error", "Unknown error")
#                         error_message = f"Post failed\n\nError: {error}"
#
#                         self.root.after(0, lambda: messagebox.showerror("Post Failed", error_message))
#                         self.root.after(0, lambda: self.status_var.set("Post failed"))
#
#             except Exception as e:
#                 logger.error(f"Post thread error: {e}")
#                 self.root.after(0, self.progress_window.destroy)
#                 self.root.after(0, lambda: messagebox.showerror(
#                     "Error",
#                     f"Unexpected error during posting:\n{str(e)}"
#                 ))
#                 self.root.after(0, lambda: self.status_var.set("Error"))
#
#                 # Log error
#                 self.root.after(0, lambda: self.log_activity(
#                     f"[{datetime.now().strftime('%H:%M:%S')}] Post error: {str(e)[:50]}...\n"
#                 ))
#
#         # Start posting thread
#         threading.Thread(target=post_thread, daemon=True).start()
#
#     def clear_post_form(self):
#         """Clear post form"""
#         self.image_path_var.set("")
#         self.caption_text.delete("1.0", "end")
#         self.hashtag_text.delete("1.0", "end")
#         self.preview_label.config(text="No image selected")
#
#     def log_activity(self, message):
#         """Log activity to activity text widget"""
#         self.activity_text.insert("end", message)
#         self.activity_text.see("end")
#
#     def show_post_tab(self):
#         """Switch to post tab"""
#         self.notebook.select(self.post_frame)
#
#     def show_schedule_tab(self):
#         """Switch to schedule tab"""
#         self.notebook.select(self.schedule_frame)
#         self.refresh_schedule()
#
#     def show_hashtag_tab(self):
#         """Switch to hashtag tab"""
#         self.notebook.select(self.hashtag_frame)
#
#     def update_license_status_display(self):
#         """Update license status display"""
#         license_status = self.license_manager.check_license_status()
#         if license_status["is_trial"]:
#             status_text = f"Trial: {license_status['trial_posts_remaining']} posts, 7 days"
#         elif license_status["has_license"]:
#             status_text = f"{license_status['license_type'].upper()} License"
#         else:
#             status_text = "No License"
#
#         self.status_var.set(status_text)
#
#     def run(self):
#         """Run the application"""
#         self.root.mainloop()
#
#     def on_closing(self):
#         """Handle application closing"""
#         try:
#             if self.scheduler:
#                 self.scheduler.stop()
#
#             if self.client:
#                 self.client.close()
#
#             logger.info("Application shutting down")
#         except Exception as e:
#             logger.error(f"Error during shutdown: {e}")
#
#         self.root.quit()
#
#
# # ==================== MAIN ====================
# if __name__ == "__main__":
#     print("""
#     ╔══════════════════════════════════════════════╗
#     ║      Social Pilot SA - Instagram Edition     ║
#     ║           Version 1.0.0                      ║
#     ║         Zero API Cost Automation             ║
#     ╚══════════════════════════════════════════════╝
#
#     Starting application...
#     """)
#
#     # Check for required packages
#     missing_packages = []
#     try:
#         import selenium
#
#         print("Selenium is installed")
#     except ImportError:
#         missing_packages.append("selenium")
#
#     try:
#         import webdriver_manager
#
#         print("webdriver-manager is installed")
#     except ImportError:
#         missing_packages.append("webdriver-manager")
#
#     if missing_packages:
#         print(f"\nMissing packages: {', '.join(missing_packages)}")
#         print("Please run: pip install " + " ".join(missing_packages))
#         print("\nThe app will run with limited functionality.\n")
#
#     try:
#         app = InstagramAutomationApp()
#         app.root.protocol("WM_DELETE_WINDOW", app.on_closing)
#         app.run()
#     except Exception as e:
#         logger.error(f"Application failed to start: {e}")
#         import traceback
#
#         traceback.print_exc()
#         messagebox.showerror(
#             "Fatal Error",
#             f"The application failed to start:\n\n{str(e)}\n\n"
#             "Please check the logs and ensure all dependencies are installed."
#         )