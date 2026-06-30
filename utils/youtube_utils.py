from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import (
    YouTubeTranscriptApi
)


# ---------------------------------
# Extract Video ID
# ---------------------------------

def extract_video_id(url: str):

    parsed_url = urlparse(url)

    if "youtube.com" in parsed_url.netloc:

        # watch?v=
        if parsed_url.path == "/watch":
            return parse_qs(
                parsed_url.query
            )["v"][0]

        # live
        elif parsed_url.path.startswith("/live/"):
            return parsed_url.path.split(
                "/live/"
            )[1]

        # shorts
        elif parsed_url.path.startswith("/shorts/"):
            return parsed_url.path.split(
                "/shorts/"
            )[1]

    elif "youtu.be" in parsed_url.netloc:

        return parsed_url.path.lstrip("/")

    raise ValueError(
        f"Invalid YouTube URL: {url}"
    )


# ---------------------------------
# Fetch Transcript
# ---------------------------------

def fetch_transcript(video_id: str):

    try:

        api = YouTubeTranscriptApi()

        transcript = api.fetch(video_id)

        transcript_text = " ".join(
            snippet.text
            for snippet in transcript
        )

        return transcript_text

    except Exception as e:

        raise Exception(
            f"Transcript Error: {str(e)}"
        )