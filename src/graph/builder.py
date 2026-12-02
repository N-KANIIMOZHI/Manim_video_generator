# from langgraph.graph import StateGraph, START, END
# from langgraph.checkpoint.memory import MemorySaver
# from src.state.models import PipelineState
# from src.nodes.script_gen import script_gen
# from src.nodes.audio_gen import audio_gen
# from src.nodes.manim_code_gen import manim_code_gen
# from src.nodes.manim_render import manim_render
# from src.nodes.final_render import final_render
# from src.gates.script_review import script_review
# from src.gates.audio_review import audio_review
# from src.gates.video_review import video_review
# from src.gates.global_review import global_review  # Import new gate

# def build_graph():
#     g = StateGraph(PipelineState)
    
#     g.add_node("script_gen", script_gen)
#     g.add_node("script_review", script_review)
#     g.add_node("audio_gen", audio_gen)
#     g.add_node("audio_review", audio_review)
#     g.add_node("manim_code_gen", manim_code_gen)
#     g.add_node("manim_render", manim_render)
#     g.add_node("video_review", video_review)
#     g.add_node("final_render", final_render)
#     g.add_node("global_review", global_review)
    
#     # 1. Script Flow
#     g.add_edge(START, "script_gen")
#     g.add_edge("script_gen", "script_review")
#     g.add_conditional_edges("script_review", lambda s: "script_review" if s["current_review_index"] < len(s["segments"]) else "audio_gen", {
#         "script_review": "script_review",
#         "audio_gen": "audio_gen",
#     })
    
#     # 2. Audio Flow
#     g.add_edge("audio_gen", "audio_review")
#     g.add_conditional_edges("audio_review", lambda s: "audio_review" if s["current_review_index"] < len(s["segments"]) else "manim_code_gen", {
#         "audio_review": "audio_review",
#         "manim_code_gen": "manim_code_gen",
#     })
    
#     # 3. Video Flow
#     g.add_edge("manim_code_gen", "manim_render")
#     g.add_edge("manim_render", "video_review")
#     g.add_conditional_edges("video_review", lambda s: "video_review" if s["current_review_index"] < len(s["segments"]) else "final_render", {
#         "video_review": "video_review",
#         "final_render": "final_render",
#     })
    
#     # 4. Final Render Flow
#     g.add_edge("final_render", "global_review")
    
#     # 5. Global Review Loop
#     def route_global(state: PipelineState):
#         if state["current_stage"] == "END":
#             return END
#         return "audio_gen" # If rejected, go directly to audio_gen for the specific segment

#     g.add_conditional_edges("global_review", route_global, {
#         END: END,
#         "audio_gen": "audio_gen" 
#     })
    
#     return g.compile(checkpointer=MemorySaver())





# from langgraph.graph import StateGraph, START, END
# from langgraph.checkpoint.memory import MemorySaver
# from src.state.models import PipelineState

# from src.nodes.script_gen import script_gen
# from src.nodes.audio_gen import audio_gen
# from src.nodes.manim_code_gen import manim_code_gen
# from src.nodes.manim_render import manim_render
# from src.nodes.final_render import final_render

# from src.gates.script_review import script_review
# from src.gates.audio_review import audio_review
# from src.gates.video_review import video_review

# def build_graph():
#     g = StateGraph(PipelineState)
    
#     g.add_node("script_gen", script_gen)
#     g.add_node("script_review", script_review)
#     g.add_node("audio_gen", audio_gen)
#     g.add_node("audio_review", audio_review)
#     g.add_node("manim_code_gen", manim_code_gen)
#     g.add_node("manim_render", manim_render)
#     g.add_node("video_review", video_review)
#     g.add_node("final_render", final_render)
    
#     def route_script(state: PipelineState):
#         if state.get("current_stage") == "generating_audio":
#             return "audio_gen"
#         return "script_review"

#     def route_audio(state: PipelineState):
#         if state.get("current_stage") == "generating_code":
#             return "manim_code_gen"
#         return "audio_review"

#     def route_video(state: PipelineState):
#         if state.get("current_stage") == "finalizing":
#             return "final_render"
#         return "video_review"

#     g.add_edge(START, "script_gen")
#     g.add_edge("script_gen", "script_review")
    
#     g.add_conditional_edges("script_review", route_script, {
#         "script_review": "script_review",
#         "audio_gen": "audio_gen"
#     })
    
#     g.add_edge("audio_gen", "audio_review")
#     g.add_conditional_edges("audio_review", route_audio, {
#         "audio_review": "audio_review",
#         "manim_code_gen": "manim_code_gen"
#     })
    
#     g.add_edge("manim_code_gen", "manim_render")
#     g.add_edge("manim_render", "video_review")
#     g.add_conditional_edges("video_review", route_video, {
#         "video_review": "video_review",
#         "final_render": "final_render"
#     })
    
#     g.add_edge("final_render", END)
    
#     return g.compile(checkpointer=MemorySaver())







from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from src.state.models import PipelineState

from src.nodes.script_gen import script_gen
from src.nodes.audio_gen import audio_gen
from src.nodes.manim_code_gen import manim_code_gen
from src.nodes.manim_render import manim_render
from src.nodes.final_render import final_render

from src.gates.script_review import script_review
from src.gates.audio_review import audio_review
from src.gates.video_review import video_review

def build_graph():
    g = StateGraph(PipelineState)
    
    g.add_node("script_gen", script_gen)
    g.add_node("script_review", script_review)
    g.add_node("audio_gen", audio_gen)
    g.add_node("audio_review", audio_review)
    g.add_node("manim_code_gen", manim_code_gen)
    g.add_node("manim_render", manim_render)
    g.add_node("video_review", video_review)
    g.add_node("final_render", final_render)
    
    def route_script(state: PipelineState):
        if state.get("current_stage") == "generating_audio":
            return "audio_gen"
        return "script_review"

    def route_audio(state: PipelineState):
        if state.get("current_stage") == "generating_code":
            return "manim_code_gen"
        elif state.get("current_stage") == "generating_audio":
            return "audio_gen"
        return "audio_review"

    def route_video(state: PipelineState):
        if state.get("current_stage") == "finalizing":
            return "final_render"
        elif state.get("current_stage") == "generating_code":
            return "manim_code_gen"
        return "video_review"

    g.add_edge(START, "script_gen")
    g.add_edge("script_gen", "script_review")
    
    g.add_conditional_edges("script_review", route_script, {
        "script_review": "script_review",
        "audio_gen": "audio_gen"
    })
    
    g.add_edge("audio_gen", "audio_review")
    g.add_conditional_edges("audio_review", route_audio, {
        "audio_review": "audio_review",
        "audio_gen": "audio_gen",
        "manim_code_gen": "manim_code_gen"
    })
    
    g.add_edge("manim_code_gen", "manim_render")
    g.add_edge("manim_render", "video_review")
    g.add_conditional_edges("video_review", route_video, {
        "video_review": "video_review",
        "manim_code_gen": "manim_code_gen",
        "final_render": "final_render"
    })
    
    g.add_edge("final_render", END)
    
    return g.compile(checkpointer=MemorySaver())