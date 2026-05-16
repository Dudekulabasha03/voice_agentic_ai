"""
System Operations Skill — Windows Compatible
Handles volume control (via pycaw) and application launching.
"""

import os
import json
import subprocess
from typing import List, Dict, Any, Callable
from core.skill import Skill


class SystemSkill(Skill):
    """Skill for system-level operations: volume control, app launching."""

    @property
    def name(self) -> str:
        return "system_skill"

    def get_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "set_volume",
                    "description": "Set system volume level (0-100) on Windows",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "level": {
                                "type": "integer",
                                "description": "Volume level from 0 (mute) to 100 (max)"
                            }
                        },
                        "required": ["level"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_app",
                    "description": "Open an application on the Windows computer",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "app_name": {
                                "type": "string",
                                "description": "Name of the application to open (e.g., 'notepad', 'calculator', 'chrome')"
                            }
                        },
                        "required": ["app_name"]
                    }
                }
            }
        ]

    def get_functions(self) -> Dict[str, Callable]:
        return {
            "set_volume": self.set_volume,
            "open_app": self.open_app
        }

    def set_volume(self, level):
        """Set system volume using pycaw (Windows Audio API)."""
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))

            # Clamp level between 0 and 100
            level = max(0, min(100, int(level)))
            scalar = level / 100.0
            volume.SetMasterVolumeLevelScalar(scalar, None)

            return json.dumps({"status": "success", "level": level})
        except ImportError:
            # Fallback: use nircmd if available, otherwise report error
            try:
                # nircmd alternative (if installed)
                nircmd_level = int(65535 * (level / 100))
                os.system(f"nircmd.exe setsysvolume {nircmd_level}")
                return json.dumps({"status": "success", "level": level, "method": "nircmd"})
            except Exception:
                return json.dumps({"status": "error", "message": "pycaw not available. Install with: pip install pycaw"})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def open_app(self, app_name):
        """Open an application on Windows with robust discovery."""
        try:
            # Common app name mappings for Windows
            app_map = {
                "chrome": ["chrome", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"],
                "google chrome": ["chrome", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"],
                "firefox": ["firefox"],
                "edge": ["msedge"],
                "notepad": ["notepad"],
                "calculator": ["calc"],
                "paint": ["mspaint"],
                "word": ["winword", "C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE"],
                "excel": ["excel", "C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE"],
                "powerpoint": ["powerpnt", "C:\\Program Files\\Microsoft Office\\root\\Office16\\POWERPNT.EXE"],
                "file explorer": ["explorer"],
                "cmd": ["cmd"],
                "terminal": ["wt"],
                "settings": ["ms-settings:"],
            }

            app_info = app_map.get(app_name.lower().strip(), [app_name])
            
            # Try each command/path until one works
            success = False
            for cmd in app_info:
                try:
                    if ":" in cmd and "\\" in cmd: # It's a full path
                        if os.path.exists(cmd):
                            subprocess.Popen(f'"{cmd}"', shell=True)
                            success = True
                            break
                    else: # It's a command name
                        subprocess.Popen(f'start {cmd}', shell=True)
                        success = True
                        break
                except Exception:
                    continue
            
            if success:
                return json.dumps({"status": "success", "app": app_name})
            else:
                return json.dumps({"status": "error", "message": f"Could not find or open {app_name}"})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

