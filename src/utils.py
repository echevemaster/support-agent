import base64
import mimetypes
from pathlib import Path
from typing import List, Dict, Any

def encode_image(image_path: str) -> str:
    """Encodes a local image file to base64."""
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    except Exception as e:
        print(f"Error encoding image {image_path}: {e}")
        return ""

def prepare_multimodal_content(text: str, image_paths: List[str], video_paths: List[str]) -> List[Any]:
    """
    Prepares the content list for LangChain/Google GenAI model.
    Note: Video support usually requires uploading to the provider's file API for Google GenAI,
    but checking constraints, we might start with basic text/image or placeholder for video 
    depending on the specific library version support for local files. 
    
    For this implementation, we will assume images are passed as base64 data URLs 
    and videos are referenced by path (actual processing might need API upload).
    """
    content = [{"type": "text", "text": text}]
    
    if image_paths:
        for path in image_paths:
            img_b64 = encode_image(path)
            if img_b64:
                mime_type, _ = mimetypes.guess_type(path)
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:{mime_type};base64,{img_b64}"}
                })
    
    if video_paths:
        # Placeholder: Real-world implementation for Gemini usually requires 
        # uploading the video to the File API and getting a URI. 
        # We will append a text note for now if direct local video isn't supported 
        # in the standard message format without upload.
        video_note = f"\n[System Note]: {len(video_paths)} video(s) attached at: {', '.join(video_paths)}. Please consider them in context."
        content[0]["text"] += video_note
        
    return content
