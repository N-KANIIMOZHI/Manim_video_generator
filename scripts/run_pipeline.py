import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uuid
import subprocess
from langgraph.types import Command
from src.graph.builder import build_graph

def main():
    print("Initializing graph...")
    graph = build_graph()
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    # Richer content for a 90-second video
    content = (
        "Magnets have two poles, North and South. The fundamental rule of magnetism is that like poles repel, "
        "and opposite poles attract. You can feel this invisible force when you try to push two North poles together. "
        "But how does this force travel through empty space? The answer is the magnetic field. "
        "A magnetic field is an invisible area of influence around a magnet. It is strongest right at the poles "
        "and gets weaker as you move further away. We can visualize this field using iron filings. "
        "When you sprinkle iron filings around a magnet, they align themselves along the magnetic field lines, "
        "creating a beautiful pattern that curves from the North pole to the South pole. "
        "These field lines show us exactly how the invisible magnetic force operates in our everyday world."
    )
    idea = (
        "Create a high-quality animation. Start by drawing a bar magnet and labeling N and S. "
        "Show two magnets repelling and attracting using dynamic arrows. Explain the concept of a magnetic field. "
        "Transition to a single magnet and draw curved magnetic field lines looping from North to South. "
        "Finally, show iron filings (small dots) moving and aligning along the field lines to visualize the invisible force."
    )
    
    print("Starting pipeline...")
    result = graph.invoke({"content": content, "idea": idea, "segments": [], "current_review_index": 0, "current_stage": "script_review"}, config)
    
    while "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        review_type = payload.get("review_type")
        
        # ---------------------------------------------------------
        # 1. SCRIPT REVIEW
        # ---------------------------------------------------------
        if review_type == "script":
            print(f"\n=== Script Review: Segment {payload['segment_id']} ===")
            print(f"Narration: {payload['narration']}")
            print(f"Visual:    {payload['visual_desc']}")
            
            ans = input("Approve? (y/n): ").strip().lower()
            if ans == 'y':
                resume_data = {"approved": True}
            else:
                feedback = input("What needs to change? (e.g., 'make it more elaborate'): ")
                resume_data = {"approved": False, "feedback": feedback}
                
        # ---------------------------------------------------------
        # 2. AUDIO REVIEW
        # ---------------------------------------------------------
        elif review_type == "audio":
            print(f"\n=== Audio Review: Segment {payload['segment_id']} ===")
            print(f"Audio saved at: {payload['audio_path']}")
            print("Playing audio...")
            # Automatically play the audio on Linux
            subprocess.run(["ffplay", "-nodisp", "-autoexit", payload['audio_path']], stderr=subprocess.DEVNULL)
            
            ans = input("Approve audio? (y/n): ").strip().lower()
            if ans == 'y':
                resume_data = {"approved": True}
            else:
                feedback = input("Audio feedback (e.g., 'too fast', 'more emotion'): ")
                resume_data = {"approved": False, "feedback": feedback}
                
        # ---------------------------------------------------------
        # 3. VIDEO REVIEW (Per Segment)
        # ---------------------------------------------------------
        elif review_type == "video":
            print(f"\n=== Video Review: Segment {payload['segment_id']} ===")
            print(f"Video saved at: {payload['video_path']}")
            print("Playing video...")
            # Automatically play the video
            subprocess.run(["ffplay", "-autoexit", payload['video_path']], stderr=subprocess.DEVNULL)
            
            ans = input("Approve this segment's video? (y/n): ").strip().lower()
            if ans == 'y':
                resume_data = {"approved": True}
            else:
                feedback = input("Feedback for this segment (e.g., 'make arrows bigger'): ")
                resume_data = {"approved": False, "feedback": feedback}

        # ---------------------------------------------------------
        # 4. GLOBAL REVIEW (Full Final Video)
        # ---------------------------------------------------------
        elif review_type == "global":
            print(f"\n=== GLOBAL FINAL VIDEO REVIEW ===")
            print(f"Final video saved at: {payload['video_path']}")
            print("Playing the full merged video...")
            subprocess.run(["ffplay", "-autoexit", payload['video_path']], stderr=subprocess.DEVNULL)
            
            ans = input("\nIs the whole video perfect? (y/n): ").strip().lower()
            if ans == 'y':
                resume_data = {"approved": True}
            else:
                timestamp = input("Enter the timestamp that needs fixing (e.g., '00:35'): ")
                feedback = input("What is wrong at this timestamp? (Both audio and video will regenerate): ")
                resume_data = {"approved": False, "timestamp": timestamp, "feedback": feedback}

        # ---------------------------------------------------------
        # RESUME PIPELINE
        # ---------------------------------------------------------
        print("\nResuming pipeline...")
        result = graph.invoke(Command(resume=resume_data), config)

    print("\n========================================")
    print("🎉 PIPELINE COMPLETE 🎉")
    print("========================================")
    print(f"FINAL OUTPUT: {result.get('final_video_path')}")

if __name__ == "__main__":
    main()