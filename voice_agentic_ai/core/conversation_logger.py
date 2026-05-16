"""
Conversation Logger — CSV-based Persistence
Stores all user-JARVIS conversations with timestamps, intent, and extracted entities.
"""

import os
import csv
import pandas as pd
from datetime import datetime
from typing import Optional, List, Dict


class ConversationLogger:
    """Logs all conversations to a CSV file for tracking and analytics."""

    # CSV column schema
    COLUMNS = [
        "timestamp",
        "user_input",
        "ai_response",
        "intent_category",
        "entities_found",
        "greetings",
        "dates",
        "emails",
        "phones",
        "commands"
    ]

    def __init__(self, csv_path: str = None):
        """Initialize the logger with a CSV file path."""
        if csv_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            csv_path = os.path.join(base_dir, "conversations.csv")
        
        self.csv_path = csv_path
        self._ensure_csv()

    def _ensure_csv(self):
        """Create the CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.COLUMNS)
            print(f"Created conversation log: {self.csv_path}")

    def log_conversation(
        self,
        user_input: str,
        ai_response: str,
        intent: str = "general",
        entities: Optional[Dict] = None
    ):
        """
        Log a single conversation exchange to CSV.

        Args:
            user_input: The user's spoken/typed input
            ai_response: JARVIS's response
            intent: Detected intent category (e.g., 'greeting', 'task', 'search')
            entities: Dict of extracted entities from RegEx processing
        """
        if entities is None:
            entities = {}

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Build entity summary string
        entity_parts = []
        for key, values in entities.items():
            if values and key not in ("intent", "commands"):
                entity_parts.append(f"{key}: {values}")
        entities_str = "; ".join(entity_parts) if entity_parts else "none"

        row = [
            timestamp,
            user_input,
            ai_response,
            intent,
            entities_str,
            ", ".join(entities.get("greetings", [])),
            ", ".join(entities.get("dates", [])),
            ", ".join(entities.get("emails", [])),
            ", ".join(entities.get("phones", [])),
            ", ".join(entities.get("commands", []))
        ]

        try:
            with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
        except Exception as e:
            print(f"CSV Write Error: {e}")

    def get_history(self, n: int = 10) -> str:
        """
        Retrieve the last N conversations as a formatted string.

        Args:
            n: Number of recent conversations to retrieve (default 10)

        Returns:
            Formatted string of recent conversations
        """
        try:
            df = pd.read_csv(self.csv_path, encoding='utf-8')
            if df.empty:
                return "No conversation history found."

            # Get last N rows, sorted by timestamp descending
            recent = df.tail(n).iloc[::-1]

            lines = [f"=== Last {min(n, len(recent))} Conversations ===\n"]
            for _, row in recent.iterrows():
                lines.append(f"[{row['timestamp']}] Intent: {row['intent_category']}")
                lines.append(f"  YOU:    {row['user_input']}")
                lines.append(f"  JARVIS: {row['ai_response'][:100]}...")
                if row.get('entities_found') and row['entities_found'] != 'none':
                    lines.append(f"  Entities: {row['entities_found']}")
                lines.append("")

            return "\n".join(lines)
        except Exception as e:
            return f"Error reading history: {e}"

    def search_conversations(self, keyword: str) -> str:
        """
        Search conversations by keyword.

        Args:
            keyword: The keyword to search for

        Returns:
            Formatted string of matching conversations
        """
        try:
            df = pd.read_csv(self.csv_path, encoding='utf-8')
            if df.empty:
                return "No conversation history found."

            # Search in user_input and ai_response columns
            mask = (
                df['user_input'].str.contains(keyword, case=False, na=False) |
                df['ai_response'].str.contains(keyword, case=False, na=False)
            )
            matches = df[mask]

            if matches.empty:
                return f"No conversations found matching '{keyword}'."

            # Sort by timestamp descending
            matches = matches.sort_values('timestamp', ascending=False)

            lines = [f"=== {len(matches)} Conversations matching '{keyword}' ===\n"]
            for _, row in matches.head(10).iterrows():
                lines.append(f"[{row['timestamp']}] Intent: {row['intent_category']}")
                lines.append(f"  YOU:    {row['user_input']}")
                lines.append(f"  JARVIS: {row['ai_response'][:100]}...")
                lines.append("")

            return "\n".join(lines)
        except Exception as e:
            return f"Error searching conversations: {e}"

    def get_stats(self) -> str:
        """
        Get analytics/statistics from conversation history.

        Returns:
            Formatted string with usage statistics
        """
        try:
            df = pd.read_csv(self.csv_path, encoding='utf-8')
            if df.empty:
                return "No conversation data available."

            total = len(df)

            # Intent distribution using collections-style counting
            intent_counts = df['intent_category'].value_counts().to_dict()

            lines = [
                f"=== Conversation Analytics ===",
                f"Total conversations: {total}",
                f"\nIntent Distribution:"
            ]
            for intent, count in sorted(intent_counts.items(), key=lambda x: x[1], reverse=True):
                pct = (count / total) * 100
                bar = "█" * int(pct / 5)
                lines.append(f"  {intent:20s} {count:4d} ({pct:.1f}%) {bar}")

            return "\n".join(lines)
        except Exception as e:
            return f"Error computing stats: {e}"
