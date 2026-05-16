"""
JARVIS AI Assistant — Main Entry Point
Voice Agentic AI Assistant for daily use.

Usage:
    python main.py          # Voice mode with GUI
    python main.py --text   # Text mode (no voice, no GUI)
"""

import os
import sys
import argparse
import threading
import time
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Load environment variables
load_dotenv()

# ═══════════════════════════════════════════════════════════════
# STARTUP BANNER
# ═══════════════════════════════════════════════════════════════

def print_banner():
    """Print a startup banner for JARVIS."""
    banner = r"""
     ____    _    ____  __     __ ___  ____
    |    |  / \  |  _ \ \ \   / /|_ _||  __|
    |    | / _ \ | |_) | \ \ / /  | | | |__
 _  | | |/ ___ \|  _ <   \ V /   | | |__  |
| |_| |/_/   \_\|_| \_\   \_/   |___||____|

    Voice Agentic AI Assistant v2.0
    Powered by Groq + LLaMA 3.3 70B
    ==========================================
    """
    print(banner)


# ═══════════════════════════════════════════════════════════════
# VALIDATION
# ═══════════════════════════════════════════════════════════════

def validate_environment():
    """Validate that all required environment variables are set."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("ERROR: GROQ_API_KEY not found in .env file.")
        print("Please set your Groq API key in the .env file:")
        print("  GROQ_API_KEY=your_key_here")
        print("Get a free key at: https://console.groq.com/")
        sys.exit(1)
    return api_key


# ═══════════════════════════════════════════════════════════════
# JARVIS MAIN LOOP
# ═══════════════════════════════════════════════════════════════

def jarvis_loop(pause_event, registry, text_mode=False):
    """
    Main conversation loop for JARVIS.
    Runs in a background thread (when GUI is active) or foreground (text mode).
    """
    from core.engine import JarvisEngine

    jarvis = JarvisEngine(registry)

    if text_mode:
        print("\nJARVIS: Jarvis Online. Ready for command (Text Mode).")
        print("Type your commands below. Type 'quit' to exit.\n")
    else:
        try:
            from core.voice import speak
            speak("Jarvis Online. Ready for command.")
        except Exception as e:
            print(f"TTS Error on startup: {e}")
            print("JARVIS: Jarvis Online. Ready for command.")

    while True:
        # Check if paused (GUI toggle)
        if pause_event.is_set():
            time.sleep(0.5)
            continue

        # ──── Get User Input ────
        if text_mode:
            try:
                user_query = input("YOU: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nShutting down JARVIS...")
                break
        else:
            try:
                from core.voice import listen
                user_query = listen()
            except Exception as e:
                print(f"Listen Error: {e}")
                time.sleep(1)
                continue

        # Skip empty or failed input
        if not user_query or user_query == "none":
            continue

        # Double-check pause after listening
        if pause_event.is_set():
            continue

        # ──── Exit Command ────
        if user_query.strip() in ("quit", "exit", "bye", "goodbye", "shutdown"):
            print("Shutting down JARVIS...")
            if not text_mode:
                try:
                    from core.voice import speak
                    speak("Goodbye. Shutting down.")
                except Exception:
                    pass
            break

        # ──── Wake Word / Command Filter ────
        direct_commands = [
            "open", "volume", "search", "create", "write", "read", "make",
            "who", "what", "when", "where", "how", "why", "thank", "hello",
            "hi", "hey", "add", "show", "save", "set", "tell", "remind",
            "note", "task", "summarize", "remember", "forget", "help",
        ]

        is_direct = any(cmd in user_query for cmd in direct_commands)

        if "jarvis" not in user_query and not is_direct:
            # Ignore background noise / unrelated speech
            print(f"[Ignored] {user_query}")
            continue

        # Remove wake word
        clean_query = user_query.replace("jarvis", "").strip()
        if not clean_query:
            clean_query = "hello"

        # ──── Process Query ────
        try:
            print(f"\n{'='*50}")
            print(f"[Processing] {clean_query}")
            print(f"{'='*50}")

            response = jarvis.run_conversation(clean_query)

            if pause_event.is_set():
                continue

            if response:
                if text_mode:
                    print(f"\nJARVIS: {response}\n")
                else:
                    try:
                        from core.voice import speak
                        speak(response)
                    except Exception as e:
                        print(f"TTS Error: {e}")
                        print(f"JARVIS: {response}")
        except Exception as e:
            error_msg = f"System error: {e}"
            print(f"[Error] {error_msg}")
            if text_mode:
                print(f"JARVIS: I encountered an error. Please try again.")
            else:
                try:
                    from core.voice import speak
                    speak("I encountered an error. Please try again.")
                except Exception:
                    print("JARVIS: I encountered an error. Please try again.")


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="JARVIS AI Assistant")
    parser.add_argument("--text", action="store_true", help="Run in text mode (no voice, no GUI)")
    args = parser.parse_args()

    print_banner()
    validate_environment()

    # ──── Load Skills ────
    from core.registry import SkillRegistry

    registry = SkillRegistry()
    skills_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skills")
    
    # Setup pause event for GUI toggle
    pause_event = threading.Event()
    context = {"pause_event": pause_event}
    
    registry.load_skills(skills_dir, context=context)

    print(f"\n✓ Loaded {len(registry.skills)} skills with {len(registry.tools_schema)} tools")
    print(f"  Skills: {', '.join(registry.skills.keys())}\n")

    if args.text:
        # ──── Text Mode: Run loop directly (no GUI) ────
        jarvis_loop(pause_event, registry, text_mode=True)
    else:
        # ──── Voice + GUI Mode ────
        # Start JARVIS loop in background thread (daemon = dies when GUI closes)
        t = threading.Thread(
            target=jarvis_loop,
            args=(pause_event, registry, False),
            daemon=True
        )
        t.start()

        # Start GUI in main thread (required for PyQt6)
        try:
            from gui.app import run_gui as run_gui_app
            run_gui_app(pause_event)
        except ImportError:
            print("PyQt6 not available. Falling back to text mode...")
            jarvis_loop(pause_event, registry, text_mode=True)
        except Exception as e:
            print(f"GUI Error: {e}")
            print("Falling back to text mode...")
            jarvis_loop(pause_event, registry, text_mode=True)


if __name__ == "__main__":
    main()