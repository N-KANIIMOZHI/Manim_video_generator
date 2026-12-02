# from typing import TypedDict, List, Optional

# class Segment(TypedDict):
#     segment_id: int
#     narration: str
#     visual_desc: str
#     label: str           # <--- ADD THIS LINE
#     approved: bool
#     feedback: str
#     audio_path: Optional[str]
#     video_path: Optional[str]
#     manim_code: Optional[str]

# class PipelineState(TypedDict):
#     content: str
#     idea: str
#     segments: List[Segment]
#     current_stage: str
#     current_review_index: int
#     final_video_path: Optional[str]  # Add this line



from typing import TypedDict, List, Optional

class Segment(TypedDict):
    segment_id: int
    narration: str
    visual_desc: str
    label: str
    script_approved: bool
    audio_approved: bool
    video_approved: bool
    feedback: str # <-- Ensure this is here
    audio_path: Optional[str]
    video_path: Optional[str]
    manim_code: Optional[str]

class PipelineState(TypedDict):
    project_id: str
    content: str
    idea: str
    segments: List[Segment]
    current_stage: str
    final_video_path: Optional[str]
    final_video_approved: bool