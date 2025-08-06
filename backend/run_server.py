#!/usr/bin/env python3
"""
Script to run the FastAPI server
"""
import uvicorn
import socket

def get_local_ip():
    """Get the local IP address"""
    try:
        # Connect to a remote address to determine the local IP
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "localhost"

if __name__ == "__main__":
    host = "0.0.0.0"
    port = 8000
    local_ip = get_local_ip()
    
    print("=" * 60)
    print("🚀 FastAPI Server Starting...")
    print("=" * 60)
    print(f"📱 Access the learning activity from any device on your network:")
    print(f"   http://{local_ip}:{port}/activity")
    print()
    print(f"🖥️  Local access:")
    print(f"   http://localhost:{port}/activity")
    print()
    print(f"🔧 API Documentation:")
    print(f"   http://{local_ip}:{port}/docs")
    print("=" * 60)
    
    uvicorn.run("app.main:app", host=host, port=port, reload=True)
