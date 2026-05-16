"""
Interaction Skill — On-Screen Agentic Capabilities
Uses PyAutoGUI for typing, clicking, and hotkeys.
Allows JARVIS to interact with other software like Excel, Notepad, etc.
"""

import json
import time
import pyautogui
import keyboard
from typing import List, Dict, Any, Callable
from core.skill import Skill


class InteractionSkill(Skill):
    """Skill for interacting with the screen/keyboard directly."""

    @property
    def name(self) -> str:
        return "interaction_skill"

    def get_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "type_text",
                    "description": "Type text on the keyboard as if a human is typing. Use this to write in open applications like Excel, Word, or Notepad.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The text to type"
                            },
                            "press_enter": {
                                "type": "boolean",
                                "description": "Whether to press Enter after typing"
                            }
                        },
                        "required": ["text"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "press_hotkey",
                    "description": "Press a combination of keys (e.g., 'ctrl', 'c' or 'alt', 'tab').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "keys": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of keys to press together"
                            }
                        },
                        "required": ["keys"]
                    }
                }
            }
        ]

    def get_functions(self) -> Dict[str, Callable]:
        return {
            "type_text": self.type_text,
            "press_hotkey": self.press_hotkey
        }

    def type_text(self, text, press_enter=True):
        """Type text using PyAutoGUI."""
        try:
            # Short delay to let user switch window if needed, 
            # but usually JARVIS does it after an 'open_app'
            time.sleep(1)
            pyautogui.write(text, interval=0.05)
            if press_enter:
                pyautogui.press('enter')
            return json.dumps({"status": "success", "text": text})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def press_hotkey(self, keys):
        """Press hotkeys."""
        try:
            pyautogui.hotkey(*keys)
            return json.dumps({"status": "success", "keys": keys})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})
