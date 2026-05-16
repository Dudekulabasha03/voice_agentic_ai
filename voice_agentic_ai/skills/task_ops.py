"""
Task & Note Management Skill
Provides agentic capabilities for managing tasks and notes with CSV persistence.
Demonstrates: CSV handling, pandas, sorting, filtering, collections usage.
"""

import os
import csv
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Callable
from core.skill import Skill


class TaskSkill(Skill):
    """Skill for managing tasks and notes — stored in CSV files."""

    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.tasks_file = os.path.join(base_dir, "tasks.csv")
        self.notes_file = os.path.join(base_dir, "notes.csv")
        self._ensure_files()

    @property
    def name(self) -> str:
        return "task_skill"

    def _ensure_files(self):
        """Create CSV files with headers if they don't exist."""
        if not os.path.exists(self.tasks_file):
            with open(self.tasks_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["id", "description", "status", "priority", "due_date", "created_at", "completed_at"])

        if not os.path.exists(self.notes_file):
            with open(self.notes_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["id", "title", "content", "created_at"])

    def _get_next_id(self, filepath: str) -> int:
        """Get the next auto-increment ID for a CSV file."""
        try:
            df = pd.read_csv(filepath, encoding='utf-8')
            if df.empty:
                return 1
            return int(df['id'].max()) + 1
        except Exception:
            return 1

    # ═══════════════════════════════════════════════════════════════
    # TOOL SCHEMAS (for Groq Function Calling)
    # ═══════════════════════════════════════════════════════════════

    def get_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Add a new task to the to-do list. Use when user says things like 'add task', 'remind me to', 'I need to', 'to-do'.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "description": {
                                "type": "string",
                                "description": "Description of the task"
                            },
                            "priority": {
                                "type": "string",
                                "enum": ["high", "medium", "low"],
                                "description": "Priority level of the task (default: medium)"
                            },
                            "due_date": {
                                "type": "string",
                                "description": "Due date in YYYY-MM-DD format (optional)"
                            }
                        },
                        "required": ["description"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "show_tasks",
                    "description": "Show tasks from the to-do list. Use when user says 'show tasks', 'my tasks', 'to-do list', 'pending tasks', 'today's tasks'.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filter_by": {
                                "type": "string",
                                "enum": ["all", "pending", "completed", "today", "high_priority"],
                                "description": "Filter tasks by status (default: pending)"
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Mark a task as completed. Use when user says 'complete task', 'mark done', 'finished task'.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "integer",
                                "description": "ID of the task to mark as complete"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task from the to-do list.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "integer",
                                "description": "ID of the task to delete"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "save_note",
                    "description": "Save a note. Use when user says 'save note', 'make a note', 'note down', 'write a note'.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string",
                                "description": "Title of the note"
                            },
                            "content": {
                                "type": "string",
                                "description": "Content of the note"
                            }
                        },
                        "required": ["title", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "show_notes",
                    "description": "Show all saved notes. Use when user says 'show notes', 'my notes', 'read notes'.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_notes",
                    "description": "Search notes by keyword.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "keyword": {
                                "type": "string",
                                "description": "Keyword to search for in notes"
                            }
                        },
                        "required": ["keyword"]
                    }
                }
            }
        ]

    def get_functions(self) -> Dict[str, Callable]:
        return {
            "add_task": self.add_task,
            "show_tasks": self.show_tasks,
            "complete_task": self.complete_task,
            "delete_task": self.delete_task,
            "save_note": self.save_note,
            "show_notes": self.show_notes,
            "search_notes": self.search_notes,
        }

    # ═══════════════════════════════════════════════════════════════
    # TASK OPERATIONS
    # ═══════════════════════════════════════════════════════════════

    def add_task(self, description: str, priority: str = "medium", due_date: str = "") -> str:
        """Add a new task to the CSV."""
        try:
            task_id = self._get_next_id(self.tasks_file)
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            with open(self.tasks_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([task_id, description, "pending", priority, due_date, created_at, ""])

            return json.dumps({
                "status": "success",
                "message": f"Task #{task_id} added: '{description}' (Priority: {priority})",
                "task_id": task_id
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def show_tasks(self, filter_by: str = "pending") -> str:
        """Show tasks with filtering and sorting."""
        try:
            df = pd.read_csv(self.tasks_file, encoding='utf-8')

            if df.empty:
                return json.dumps({"status": "success", "message": "No tasks found. Your to-do list is empty!"})

            # Apply filters
            if filter_by == "pending":
                df = df[df['status'] == 'pending']
            elif filter_by == "completed":
                df = df[df['status'] == 'completed']
            elif filter_by == "today":
                today = datetime.now().strftime("%Y-%m-%d")
                df = df[(df['due_date'] == today) | (df['status'] == 'pending')]
            elif filter_by == "high_priority":
                df = df[(df['priority'] == 'high') & (df['status'] == 'pending')]

            if df.empty:
                return json.dumps({"status": "success", "message": f"No {filter_by} tasks found."})

            # Sort: high priority first, then by creation date
            priority_order = {'high': 0, 'medium': 1, 'low': 2}
            df['priority_rank'] = df['priority'].map(priority_order).fillna(1)
            df = df.sort_values(['priority_rank', 'created_at'], ascending=[True, False])

            # Format output
            task_list = []
            for _, row in df.iterrows():
                status_icon = "✅" if row['status'] == 'completed' else "⬜"
                priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(row['priority'], "⚪")
                due = f" (Due: {row['due_date']})" if pd.notna(row.get('due_date')) and row['due_date'] else ""
                task_list.append(
                    f"{status_icon} #{int(row['id'])} {priority_icon} {row['description']}{due}"
                )

            return json.dumps({
                "status": "success",
                "filter": filter_by,
                "count": len(task_list),
                "tasks": "\n".join(task_list)
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def complete_task(self, task_id: int) -> str:
        """Mark a task as completed."""
        try:
            df = pd.read_csv(self.tasks_file, encoding='utf-8')

            if task_id not in df['id'].values:
                return json.dumps({"status": "error", "message": f"Task #{task_id} not found."})

            df.loc[df['id'] == task_id, 'status'] = 'completed'
            df.loc[df['id'] == task_id, 'completed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            df.to_csv(self.tasks_file, index=False, encoding='utf-8')

            task_desc = df.loc[df['id'] == task_id, 'description'].values[0]
            return json.dumps({
                "status": "success",
                "message": f"Task #{task_id} '{task_desc}' marked as completed! ✅"
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def delete_task(self, task_id: int) -> str:
        """Delete a task from the list."""
        try:
            df = pd.read_csv(self.tasks_file, encoding='utf-8')

            if task_id not in df['id'].values:
                return json.dumps({"status": "error", "message": f"Task #{task_id} not found."})

            task_desc = df.loc[df['id'] == task_id, 'description'].values[0]
            df = df[df['id'] != task_id]
            df.to_csv(self.tasks_file, index=False, encoding='utf-8')

            return json.dumps({
                "status": "success",
                "message": f"Task #{task_id} '{task_desc}' deleted."
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    # ═══════════════════════════════════════════════════════════════
    # NOTE OPERATIONS
    # ═══════════════════════════════════════════════════════════════

    def save_note(self, title: str, content: str) -> str:
        """Save a new note to CSV."""
        try:
            note_id = self._get_next_id(self.notes_file)
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            with open(self.notes_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([note_id, title, content, created_at])

            return json.dumps({
                "status": "success",
                "message": f"Note #{note_id} saved: '{title}'",
                "note_id": note_id
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def show_notes(self) -> str:
        """Show all saved notes, sorted by creation date (newest first)."""
        try:
            df = pd.read_csv(self.notes_file, encoding='utf-8')

            if df.empty:
                return json.dumps({"status": "success", "message": "No notes found."})

            # Sort by newest first
            df = df.sort_values('created_at', ascending=False)

            notes_list = []
            for _, row in df.iterrows():
                notes_list.append(
                    f"📝 #{int(row['id'])} [{row['created_at']}] {row['title']}: {row['content'][:80]}..."
                )

            return json.dumps({
                "status": "success",
                "count": len(notes_list),
                "notes": "\n".join(notes_list)
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def search_notes(self, keyword: str) -> str:
        """Search notes by keyword in title or content."""
        try:
            df = pd.read_csv(self.notes_file, encoding='utf-8')

            if df.empty:
                return json.dumps({"status": "success", "message": "No notes to search."})

            # Search in both title and content
            mask = (
                df['title'].str.contains(keyword, case=False, na=False) |
                df['content'].str.contains(keyword, case=False, na=False)
            )
            matches = df[mask].sort_values('created_at', ascending=False)

            if matches.empty:
                return json.dumps({"status": "success", "message": f"No notes found matching '{keyword}'."})

            notes_list = []
            for _, row in matches.iterrows():
                notes_list.append(
                    f"📝 #{int(row['id'])} {row['title']}: {row['content'][:80]}..."
                )

            return json.dumps({
                "status": "success",
                "count": len(notes_list),
                "notes": "\n".join(notes_list)
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})
