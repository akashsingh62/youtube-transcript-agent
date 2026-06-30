# from typing_extensions import TypedDict


# class State(TypedDict):
#     video_url: str
#     video_id: str
#     transcript: str
#     summary: str






from typing_extensions import TypedDict
from typing import Any


class State(TypedDict):
    video_url: str
    video_id: str
    transcript: str
    summary: str
    vectorstore: Any