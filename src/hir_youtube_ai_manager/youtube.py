"""Policy-safe YouTube Data API integration helpers."""

from pathlib import Path
import os
import json


def check_oauth_setup() -> dict:
    """Validate local OAuth configuration without printing secrets."""
    client_file = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE")
    token_file = os.getenv("YOUTUBE_TOKEN_FILE")
    issues = []

    if not client_file:
        issues.append("YOUTUBE_CLIENT_SECRETS_FILE is not set")
    elif not Path(client_file).is_file():
        issues.append("YOUTUBE_CLIENT_SECRETS_FILE does not exist")
    if not token_file:
        issues.append("YOUTUBE_TOKEN_FILE is not set")
    elif not Path(token_file).is_file():
        issues.append("YOUTUBE_TOKEN_FILE does not exist yet; first OAuth run can create it")

    if client_file and Path(client_file).is_file():
        try:
            data = json.loads(Path(client_file).read_text(encoding="utf-8"))
            if "installed" not in data and "web" not in data:
                issues.append("OAuth client JSON does not contain installed or web configuration")
        except (json.JSONDecodeError, OSError):
            issues.append("OAuth client JSON is unreadable")

    try:
        import googleapiclient  # noqa: F401
        import google_auth_oauthlib  # noqa: F401
    except ImportError:
        issues.append("Install the 'youtube' extra")

    return {
        "ready": not [issue for issue in issues if "does not exist yet" not in issue],
        "issues": issues,
        "scope": "https://www.googleapis.com/auth/youtube.upload",
        "privacy": "private",
    }


def check_private_smoke(video_path: str) -> dict:
    """Validate prerequisites for a private-only smoke upload without calling YouTube."""
    setup = check_oauth_setup()
    issues = list(setup["issues"])
    path = Path(video_path)
    if not path.is_file():
        issues.append("Test MP4 does not exist")
    elif path.suffix.lower() != ".mp4":
        issues.append("Test upload must be an MP4")
    if os.getenv("HIR_APPROVED_PRIVATE_UPLOAD") != "true":
        issues.append("HIR_APPROVED_PRIVATE_UPLOAD must be true for an explicit smoke upload")

    blocker = [issue for issue in issues if "does not exist yet" not in issue]
    return {
        "ready": not blocker,
        "issues": issues,
        "live_call": "blocked",
        "privacy": "private",
    }


def upload_private(video_path: str, title: str, description: str) -> dict:
    """Upload a video as private only after explicit environment approval."""
    if os.getenv("HIR_APPROVED_PRIVATE_UPLOAD") != "true":
        raise PermissionError("Set HIR_APPROVED_PRIVATE_UPLOAD=true only after human approval")

    path = Path(video_path)
    if not path.is_file():
        raise FileNotFoundError(video_path)
    if not title.strip():
        raise ValueError("title must not be empty")

    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        raise RuntimeError("Install the 'youtube' extra: pip install -e '.[youtube]'") from exc

    scopes = ["https://www.googleapis.com/auth/youtube.upload"]
    token_path = Path(os.environ["YOUTUBE_TOKEN_FILE"])
    client_path = Path(os.environ["YOUTUBE_CLIENT_SECRETS_FILE"])

    if token_path.is_file():
        credentials = Credentials.from_authorized_user_file(str(token_path), scopes)
    else:
        flow = InstalledAppFlow.from_client_secrets_file(str(client_path), scopes)
        credentials = flow.run_local_server(port=0)
        token_path.write_text(credentials.to_json(), encoding="utf-8")

    youtube = build("youtube", "v3", credentials=credentials)
    media = MediaFileUpload(str(path), resumable=True)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title, "description": description, "categoryId": "27"},
            "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False},
        },
        media_body=media,
    )
    response = request.execute()
    return {"id": response.get("id"), "privacyStatus": "private"}

