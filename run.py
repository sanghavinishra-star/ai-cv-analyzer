"""
TalentPulse AI - Single-Command Launcher
Runs pre-flight system checks, starts FastAPI / Uvicorn server, and opens the web application.
"""
import os
import sys
import time
import socket
import webbrowser
import threading

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) == 0

def open_browser_after_delay(url: str, delay: float = 1.5):
    time.sleep(delay)
    print(f"[*] Opening browser at {url}...")
    try:
        webbrowser.open(url)
    except Exception:
        pass

def main():
    print("=" * 70)
    print("   TalentPulse AI: Enterprise CV Analyzer & System Design Suite")
    print("=" * 70)

    # 1. Pre-flight dependency check
    print("[*] Running pre-flight dependency check...")
    required_packages = ["fastapi", "uvicorn", "pydantic", "pypdf", "docx", "sklearn"]
    missing = []
    for pkg in required_packages:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)

    if missing:
        print(f"[!] Missing required packages: {', '.join(missing)}")
        print("[!] Please run: pip install -r requirements.txt")
        sys.exit(1)
    print("[+] All core dependencies verified.")

    # 2. Port selection
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "127.0.0.1")
    
    if is_port_in_use(port, host):
        print(f"[!] Port {port} is already in use. Checking alternate port 8001...")
        port = 8001

    url = f"http://{host}:{port}"
    print(f"[+] Server starting on: {url}")
    print(f"[+] Interactive Dashboard: {url}")
    print(f"[+] OpenAPI Documentation: {url}/docs")
    print("[+] Press Ctrl+C to terminate the server.\n")

    # 3. Schedule auto browser launch
    threading.Thread(target=open_browser_after_delay, args=(url,), daemon=True).start()

    # 4. Start Uvicorn
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=False,
        log_level="info"
    )

if __name__ == "__main__":
    main()
