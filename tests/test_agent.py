import sys
import os
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))

from models import IncidentRequest
from agent import app

import asyncio

async def test_agent_run():
    print("running generic test...")
    # Mock request
    req = IncidentRequest(
        text=" production DB is down! Users cannot login. This is urgent!",
        image_paths=[], # Add a path here to test images if available
        video_paths=[],
        user_id="alice@example.com",
        user_role="admin",
        timestamp=datetime.now().isoformat()
    )
    
    if "GOOGLE_API_KEY" not in os.environ:
        os.environ["GOOGLE_API_KEY"] = "dummy_key_for_structure_check"

    print(f"Invoking graph with request: {req.text}")
    try:
        # Use ainvoke for async graph
        result = await app.ainvoke({"request": req, "messages": []})
        print("\n--- Result ---")
        for m in result.get("messages", []):
            print(m)
            
        print("\n--- Analysis ---")
        print(result.get("analysis"))
    except Exception as e:
        print(f"\nCaught exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_agent_run())
