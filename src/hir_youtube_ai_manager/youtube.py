"""Policy-safe YouTube Data API integration helpers."""

from pathlib import Path
import os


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

