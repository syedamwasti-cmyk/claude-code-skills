#!/usr/bin/env python3
"""
Blotato Bulk Scheduler
Uploads media and schedules social media posts to Blotato API.
"""

import csv
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
import urllib.request
import urllib.error

# =============================================================================
# CONFIGURATION
# =============================================================================

API_KEY = os.environ.get("BLOTATO_API_KEY", "YOUR_BLOTATO_API_KEY_HERE")
BASE_URL = "https://backend.blotato.com/v2"
TIMEZONE = "America/Toronto"

# Account IDs for each platform
ACCOUNTS = {
    "twitter": "9102",
    "linkedin": "8251",
    "instagram": "19885",
    "facebook": "12870",
    "bluesky": "12872",
    "youtube": "17874",
    "threads": "3560",
    "tiktok": "20263",
}

# Facebook page ID
FACEBOOK_PAGE_ID = "100224776504039"

# Rate limit delays (seconds)
MEDIA_UPLOAD_DELAY = 6.5  # 10 requests/min = 6 seconds + buffer
POST_SCHEDULE_DELAY = 2.5  # 30 requests/min = 2 seconds + buffer

# =============================================================================
# API FUNCTIONS
# =============================================================================

def api_request(method, endpoint, data=None, timeout=120):
    """Make an API request to Blotato."""
    url = f"{BASE_URL}{endpoint}"
    headers = {
        "Content-Type": "application/json",
        "blotato-api-key": API_KEY,
    }

    request_data = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=request_data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        try:
            error_data = json.loads(error_body)
            return {"error": True, "status": e.code, "message": error_data.get("message", str(e))}
        except:
            return {"error": True, "status": e.code, "message": str(e)}
    except Exception as e:
        return {"error": True, "status": 0, "message": str(e)}


def upload_media(file_path):
    """Upload a media file to Blotato and return the hosted URL."""
    # Read file and convert to base64
    import base64

    with open(file_path, "rb") as f:
        file_data = base64.b64encode(f.read()).decode("utf-8")

    # Determine mime type
    ext = Path(file_path).suffix.lower()
    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".avi": "video/x-msvideo",
        ".webm": "video/webm",
    }
    mime_type = mime_types.get(ext, "application/octet-stream")

    # Create data URL
    data_url = f"data:{mime_type};base64,{file_data}"

    result = api_request("POST", "/media", {"url": data_url}, timeout=300)

    if result.get("error"):
        return None, result.get("message", "Unknown error")

    return result.get("url"), None


def schedule_post(post_data, scheduled_time, platforms):
    """Schedule a post to multiple platforms."""
    results = []

    for platform in platforms:
        account_id = ACCOUNTS.get(platform)
        if not account_id:
            results.append({
                "platform": platform,
                "success": False,
                "error": f"Unknown platform: {platform}"
            })
            continue

        # Build target object based on platform
        target = {"targetType": platform}

        if platform == "facebook":
            target["pageId"] = FACEBOOK_PAGE_ID
        elif platform == "youtube":
            # YouTube requires title and privacy
            target["title"] = post_data["text"][:100] if post_data["text"] else "Untitled"
            target["privacyStatus"] = "public"
            target["shouldNotifySubscribers"] = True
        elif platform == "tiktok":
            # TikTok requires privacy settings
            target["privacyLevel"] = "PUBLIC_TO_EVERYONE"
            target["disabledComments"] = False
            target["disabledDuet"] = False
            target["disabledStitch"] = False

        # Build content object
        content = {
            "text": post_data["text"],
            "mediaUrls": post_data.get("media_urls", []),
            "platform": platform,
        }

        # Build request body
        body = {
            "post": {
                "accountId": account_id,
                "content": content,
                "target": target,
            },
            "scheduledTime": scheduled_time,
        }

        result = api_request("POST", "/posts", body)

        if result.get("error"):
            results.append({
                "platform": platform,
                "success": False,
                "error": result.get("message", "Unknown error")
            })
        else:
            results.append({
                "platform": platform,
                "success": True,
                "postSubmissionId": result.get("postSubmissionId")
            })

        # Rate limit delay between platforms
        time.sleep(POST_SCHEDULE_DELAY)

    return results


# =============================================================================
# CSV PARSING
# =============================================================================

def parse_posts_csv(csv_path, media_folder):
    """Parse posts.csv and validate all data."""
    posts = []
    errors = []

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        for row_num, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
            post = {"row": row_num}

            # Validate date
            try:
                date_str = row.get("date", "").strip()
                datetime.strptime(date_str, "%Y-%m-%d")
                post["date"] = date_str
            except ValueError:
                errors.append(f"Row {row_num}: Invalid date format '{row.get('date')}' (expected YYYY-MM-DD)")
                continue

            # Validate time
            try:
                time_str = row.get("time", "").strip()
                datetime.strptime(time_str, "%H:%M")
                post["time"] = time_str
            except ValueError:
                errors.append(f"Row {row_num}: Invalid time format '{row.get('time')}' (expected HH:MM)")
                continue

            # Get text
            post["text"] = row.get("text", "").strip()

            # Parse media files
            media_str = row.get("media", "").strip()
            post["media_files"] = []
            if media_str:
                for filename in media_str.split(";"):
                    filename = filename.strip()
                    if filename:
                        file_path = media_folder / filename
                        if not file_path.exists():
                            errors.append(f"Row {row_num}: Media file not found: {filename}")
                        else:
                            post["media_files"].append(file_path)

            # Parse platforms
            platforms_str = row.get("platforms", "").strip()
            if not platforms_str:
                errors.append(f"Row {row_num}: No platforms specified")
                continue

            post["platforms"] = []
            for platform in platforms_str.split(";"):
                platform = platform.strip().lower()
                if platform:
                    if platform not in ACCOUNTS:
                        errors.append(f"Row {row_num}: Unknown platform '{platform}'")
                    else:
                        post["platforms"].append(platform)

            if not post["platforms"]:
                errors.append(f"Row {row_num}: No valid platforms specified")
                continue

            posts.append(post)

    return posts, errors


# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    # Parse arguments
    if len(sys.argv) < 2:
        print("Usage: python blotato_scheduler.py <folder-path> [--dry-run]")
        sys.exit(1)

    folder_path = Path(sys.argv[1])
    dry_run = "--dry-run" in sys.argv

    if dry_run:
        print("=== DRY RUN MODE - No actual API calls will be made ===\n")

    # Validate folder
    if not folder_path.exists():
        print(f"Error: Folder not found: {folder_path}")
        sys.exit(1)

    csv_path = folder_path / "posts.csv"
    media_folder = folder_path / "media"

    if not csv_path.exists():
        print(f"Error: posts.csv not found in {folder_path}")
        sys.exit(1)

    if not media_folder.exists():
        print(f"Warning: media/ folder not found - assuming text-only posts")
        media_folder.mkdir(exist_ok=True)

    # Parse CSV
    print("Parsing posts.csv...")
    posts, errors = parse_posts_csv(csv_path, media_folder)

    if errors:
        print("\nValidation errors:")
        for error in errors:
            print(f"  - {error}")
        print()

    if not posts:
        print("No valid posts found.")
        sys.exit(1)

    print(f"Found {len(posts)} valid posts\n")

    # Collect all unique media files
    all_media_files = set()
    for post in posts:
        for media_file in post.get("media_files", []):
            all_media_files.add(media_file)

    # Upload media files
    media_url_map = {}
    if all_media_files:
        print(f"Uploading {len(all_media_files)} media files...")
        for media_file in sorted(all_media_files):
            filename = media_file.name
            if dry_run:
                print(f"  [DRY RUN] Would upload: {filename}")
                media_url_map[str(media_file)] = f"https://example.com/{filename}"
            else:
                print(f"  Uploading: {filename}...", end=" ", flush=True)
                url, error = upload_media(media_file)
                if error:
                    print(f"FAILED - {error}")
                else:
                    print(f"OK")
                    media_url_map[str(media_file)] = url
                time.sleep(MEDIA_UPLOAD_DELAY)
        print()

    # Schedule posts
    print(f"Scheduling {len(posts)} posts...")
    success_count = 0
    failure_count = 0

    for post in posts:
        # Build ISO 8601 timestamp
        # Note: This creates a naive datetime, Blotato may interpret based on account settings
        scheduled_dt = datetime.strptime(f"{post['date']} {post['time']}", "%Y-%m-%d %H:%M")
        scheduled_time = scheduled_dt.strftime("%Y-%m-%dT%H:%M:00")

        # Get media URLs for this post
        post["media_urls"] = []
        for media_file in post.get("media_files", []):
            url = media_url_map.get(str(media_file))
            if url:
                post["media_urls"].append(url)

        platforms_str = ", ".join(post["platforms"])

        if dry_run:
            print(f"  [DRY RUN] Would schedule for {post['date']} {post['time']} to {platforms_str}")
            print(f"            Text: {post['text'][:50]}{'...' if len(post['text']) > 50 else ''}")
            if post["media_urls"]:
                print(f"            Media: {len(post['media_urls'])} file(s)")
            success_count += 1
        else:
            print(f"  Scheduling for {post['date']} {post['time']} to {platforms_str}...", end=" ", flush=True)
            results = schedule_post(post, scheduled_time, post["platforms"])

            all_success = all(r["success"] for r in results)
            if all_success:
                print("OK")
                success_count += 1
            else:
                failed = [r for r in results if not r["success"]]
                print(f"PARTIAL - {len(failed)} platform(s) failed")
                for r in failed:
                    print(f"            {r['platform']}: {r['error']}")
                failure_count += 1

    # Summary
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Total posts processed: {len(posts)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {failure_count}")

    if not dry_run:
        print(f"\nView your queue: https://my.blotato.com/queue")
        if failure_count > 0:
            print(f"Check failed posts: https://my.blotato.com/failed")


if __name__ == "__main__":
    main()
