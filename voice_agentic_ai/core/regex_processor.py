"""
RegEx Processor — Pattern Matching & Intent Detection Engine
Extensive use of Python `re` library for entity extraction and intent classification.
This is a critical component for the hackathon (20 marks for RegEx & Pattern Matching).
"""

import re
from collections import Counter, OrderedDict
from typing import Dict, List, Tuple, Optional


class RegExProcessor:
    """
    Processes text input to extract entities and classify intent using RegEx.

    Capabilities:
        - Greeting detection
        - Date/time extraction (multiple formats)
        - Email ID validation & extraction
        - Phone number extraction & validation
        - Command/keyword detection
        - Intent classification
    """

    # ═══════════════════════════════════════════════════════════════
    # PATTERN DEFINITIONS
    # ═══════════════════════════════════════════════════════════════

    # --- Greetings ---
    GREETING_PATTERN = re.compile(
        r'\b(hello|hi|hey|greetings|good\s+morning|good\s+afternoon|good\s+evening|'
        r'good\s+night|howdy|sup|what\'?s\s+up|yo|hiya|namaste|salaam|bonjour)\b',
        re.IGNORECASE
    )

    # --- Farewell ---
    FAREWELL_PATTERN = re.compile(
        r'\b(goodbye|bye|see\s+you|take\s+care|good\s+night|later|farewell|ciao|adios)\b',
        re.IGNORECASE
    )

    # --- Thank You ---
    THANKS_PATTERN = re.compile(
        r'\b(thank\s*you|thanks|thank\s*u|thx|appreciate\s+it|much\s+appreciated)\b',
        re.IGNORECASE
    )

    # --- Date Patterns (multiple formats) ---
    DATE_PATTERNS = [
        # DD/MM/YYYY or DD-MM-YYYY or MM/DD/YYYY
        re.compile(r'\b(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})\b'),
        # Month DD, YYYY (e.g., "May 16, 2026" or "January 1 2025")
        re.compile(
            r'\b((?:January|February|March|April|May|June|July|August|September|'
            r'October|November|December)\s+\d{1,2}(?:st|nd|rd|th)?,?\s*\d{2,4})\b',
            re.IGNORECASE
        ),
        # DD Month YYYY (e.g., "16 May 2026")
        re.compile(
            r'\b(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|'
            r'September|October|November|December)\s+\d{2,4})\b',
            re.IGNORECASE
        ),
        # Relative dates
        re.compile(
            r'\b(today|tomorrow|yesterday|day\s+after\s+tomorrow|'
            r'next\s+(?:week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|'
            r'last\s+(?:week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|'
            r'this\s+(?:week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b',
            re.IGNORECASE
        ),
    ]

    # --- Time Patterns ---
    TIME_PATTERNS = [
        # 12-hour format: 3pm, 3:30 PM, 03:30:00 AM
        re.compile(r'\b(\d{1,2}(?::\d{2})?(?::\d{2})?\s*(?:am|pm|AM|PM|a\.m\.|p\.m\.))\b'),
        # 24-hour format: 15:30, 23:59
        re.compile(r'\b([01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b'),
        # Relative time references
        re.compile(
            r'\b(in\s+\d+\s+(?:minutes?|hours?|mins?|hrs?)|'
            r'after\s+\d+\s+(?:minutes?|hours?)|right\s+now|immediately)\b',
            re.IGNORECASE
        ),
    ]

    # --- Email Pattern (RFC 5322 simplified) ---
    EMAIL_PATTERN = re.compile(
        r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}',
        re.IGNORECASE
    )

    # --- Phone Number Patterns ---
    PHONE_PATTERNS = [
        # International: +91 9876543210, +1-234-567-8901
        re.compile(r'\+\d{1,3}[\s\-]?\d{10}'),
        re.compile(r'\+\d{1,3}[\s\-]?\d{3}[\s\-]?\d{3}[\s\-]?\d{4}'),
        # Indian: 10-digit, optionally with 0 prefix
        re.compile(r'\b0?\d{10}\b'),
        # US format: (123) 456-7890 or 123-456-7890
        re.compile(r'\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}'),
    ]

    # --- Command Keywords ---
    COMMAND_PATTERN = re.compile(
        r'\b(open|close|search|create|save|show|set|read|write|send|delete|'
        r'add|remove|list|play|stop|pause|resume|find|run|start|exit|quit|'
        r'shutdown|restart|calculate|summarize|summarise|remind|schedule|'
        r'remember|forget|help|cancel|undo|make|update|edit|copy|move)\b',
        re.IGNORECASE
    )

    # --- Question Keywords ---
    QUESTION_PATTERN = re.compile(
        r'\b(who|what|when|where|why|how|which|whose|whom|'
        r'is\s+it|are\s+there|can\s+you|could\s+you|will\s+you|would\s+you|'
        r'do\s+you|does\s+it|tell\s+me|explain)\b',
        re.IGNORECASE
    )

    # ═══════════════════════════════════════════════════════════════
    # INTENT CLASSIFICATION RULES (pattern → intent mapping)
    # ═══════════════════════════════════════════════════════════════

    INTENT_RULES = OrderedDict([
        # Task management intents
        ("task_management", re.compile(
            r'\b(add\s+task|show\s+tasks?|my\s+tasks?|to\s*do|pending\s+tasks?|'
            r'complete\s+task|mark\s+(?:as\s+)?(?:done|complete)|task\s+list)\b',
            re.IGNORECASE
        )),

        # Note-taking intents
        ("note_taking", re.compile(
            r'\b(save\s+(?:a\s+)?note|make\s+(?:a\s+)?note|take\s+(?:a\s+)?note|'
            r'write\s+(?:a\s+)?note|show\s+notes?|my\s+notes?|note\s+down)\b',
            re.IGNORECASE
        )),

        # Summarization intents
        ("summarization", re.compile(
            r'\b(summarize|summarise|summary|brief|recap|overview|tldr|tl;dr|'
            r'sum\s+up|break\s+down|in\s+short)\b',
            re.IGNORECASE
        )),

        # Web/search intents
        ("web_search", re.compile(
            r'\b(search\s+(?:for|about|google)?|google|look\s+up|find\s+(?:out|info)|'
            r'browse|web\s+search)\b',
            re.IGNORECASE
        )),

        # System control intents
        ("system_control", re.compile(
            r'\b(open\s+\w+|close\s+\w+|set\s+volume|volume\s+(?:up|down|to)|'
            r'brightness|mute|unmute|shutdown|restart|lock\s+screen)\b',
            re.IGNORECASE
        )),

        # Email intents
        ("email", re.compile(
            r'\b(send\s+(?:an?\s+)?email|compose\s+(?:an?\s+)?email|'
            r'check\s+(?:my\s+)?(?:email|inbox|mail)|read\s+(?:my\s+)?email)\b',
            re.IGNORECASE
        )),

        # Weather intents
        ("weather", re.compile(
            r'\b(weather|temperature|forecast|rain|sunny|cloudy|humid|'
            r'how\s+(?:is\s+the\s+)?weather|climate)\b',
            re.IGNORECASE
        )),

        # DateTime intents
        ("datetime", re.compile(
            r'\b(what\s+time|current\s+time|what\s+(?:is\s+)?(?:the\s+)?date|'
            r'today\'?s?\s+date|what\s+day)\b',
            re.IGNORECASE
        )),

        # Memory intents
        ("memory", re.compile(
            r'\b(remember\s+(?:that|my|this)|recall|what\s+(?:is|was)\s+my|'
            r'do\s+you\s+remember|forget\s+(?:about|my)|my\s+memories)\b',
            re.IGNORECASE
        )),

        # File operation intents
        ("file_operations", re.compile(
            r'\b(create\s+(?:a\s+)?file|read\s+(?:a\s+)?file|write\s+to\s+(?:a\s+)?file|'
            r'open\s+file|save\s+file|delete\s+file)\b',
            re.IGNORECASE
        )),

        # General greeting (lowest priority)
        ("greeting", re.compile(
            r'\b(hello|hi|hey|good\s+morning|good\s+afternoon|good\s+evening|'
            r'how\s+are\s+you|what\'?s\s+up)\b',
            re.IGNORECASE
        )),

        # Farewell
        ("farewell", re.compile(
            r'\b(goodbye|bye|see\s+you|take\s+care|good\s+night|quit|exit)\b',
            re.IGNORECASE
        )),
    ])

    # ═══════════════════════════════════════════════════════════════
    # EXTRACTION METHODS
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def extract_greetings(text: str) -> List[str]:
        """Extract greeting phrases from text."""
        matches = RegExProcessor.GREETING_PATTERN.findall(text)
        return [m.lower() for m in matches]

    @staticmethod
    def extract_farewells(text: str) -> List[str]:
        """Extract farewell phrases from text."""
        matches = RegExProcessor.FAREWELL_PATTERN.findall(text)
        return [m.lower() for m in matches]

    @staticmethod
    def extract_thanks(text: str) -> List[str]:
        """Extract thank-you phrases from text."""
        matches = RegExProcessor.THANKS_PATTERN.findall(text)
        return [m.lower() for m in matches]

    @staticmethod
    def extract_dates(text: str) -> List[str]:
        """Extract all date references from text (absolute and relative)."""
        dates = []
        for pattern in RegExProcessor.DATE_PATTERNS:
            matches = pattern.findall(text)
            dates.extend(matches)
        # Deduplicate while preserving order
        seen = set()
        unique = []
        for d in dates:
            d_lower = d.lower().strip()
            if d_lower not in seen:
                seen.add(d_lower)
                unique.append(d.strip())
        return unique

    @staticmethod
    def extract_times(text: str) -> List[str]:
        """Extract time references from text."""
        times = []
        for pattern in RegExProcessor.TIME_PATTERNS:
            matches = pattern.findall(text)
            if isinstance(matches, list):
                times.extend([m if isinstance(m, str) else m[0] for m in matches])
        return list(set(times))

    @staticmethod
    def extract_emails(text: str) -> List[str]:
        """Extract email addresses from text."""
        matches = RegExProcessor.EMAIL_PATTERN.findall(text)
        return list(set(matches))

    @staticmethod
    def extract_phones(text: str) -> List[str]:
        """Extract phone numbers from text."""
        phones = []
        for pattern in RegExProcessor.PHONE_PATTERNS:
            matches = pattern.findall(text)
            phones.extend(matches)
        # Deduplicate and filter out unlikely matches (less than 7 digits)
        seen = set()
        unique = []
        for p in phones:
            digits = re.sub(r'\D', '', p)
            if len(digits) >= 7 and digits not in seen:
                seen.add(digits)
                unique.append(p.strip())
        return unique

    @staticmethod
    def extract_commands(text: str) -> List[str]:
        """Extract command keywords from text."""
        matches = RegExProcessor.COMMAND_PATTERN.findall(text)
        return [m.lower() for m in matches]

    @staticmethod
    def extract_questions(text: str) -> List[str]:
        """Extract question keywords from text."""
        matches = RegExProcessor.QUESTION_PATTERN.findall(text)
        return [m.lower() for m in matches]

    # ═══════════════════════════════════════════════════════════════
    # VALIDATION METHODS
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate an email address using strict RegEx.

        Returns:
            True if the email is valid, False otherwise
        """
        strict_pattern = re.compile(
            r'^[a-zA-Z0-9]'           # Must start with alphanumeric
            r'[a-zA-Z0-9._%+\-]*'    # Allowed characters in local part
            r'@'                       # @ separator
            r'[a-zA-Z0-9.\-]+'        # Domain
            r'\.'                      # Dot before TLD
            r'[a-zA-Z]{2,}$'          # TLD (at least 2 chars)
        )
        return bool(strict_pattern.match(email.strip()))

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Validate a phone number (Indian or international format).

        Returns:
            True if the phone number is valid, False otherwise
        """
        digits = re.sub(r'\D', '', phone)
        # Valid if 10 digits (Indian) or 11-13 digits (with country code)
        return len(digits) in (10, 11, 12, 13)

    # ═══════════════════════════════════════════════════════════════
    # INTENT CLASSIFICATION
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def classify_intent(text: str) -> str:
        """
        Classify the intent of the user's input using pattern matching.

        The rules are checked in priority order (OrderedDict).
        First match wins.

        Returns:
            Intent string (e.g., 'task_management', 'greeting', 'general')
        """
        for intent_name, pattern in RegExProcessor.INTENT_RULES.items():
            if pattern.search(text):
                return intent_name

        # If we have questions, it's a general question
        if RegExProcessor.QUESTION_PATTERN.search(text):
            return "general_question"

        return "general"

    # ═══════════════════════════════════════════════════════════════
    # MASTER EXTRACTION METHOD
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def extract_all(text: str) -> Dict:
        """
        Run all extraction and classification on the input text.

        Returns:
            Dictionary containing:
                - greetings: List[str]
                - farewells: List[str]
                - thanks: List[str]
                - dates: List[str]
                - times: List[str]
                - emails: List[str]
                - phones: List[str]
                - commands: List[str]
                - questions: List[str]
                - intent: str
                - has_entities: bool
        """
        result = {
            "greetings": RegExProcessor.extract_greetings(text),
            "farewells": RegExProcessor.extract_farewells(text),
            "thanks": RegExProcessor.extract_thanks(text),
            "dates": RegExProcessor.extract_dates(text),
            "times": RegExProcessor.extract_times(text),
            "emails": RegExProcessor.extract_emails(text),
            "phones": RegExProcessor.extract_phones(text),
            "commands": RegExProcessor.extract_commands(text),
            "questions": RegExProcessor.extract_questions(text),
            "intent": RegExProcessor.classify_intent(text),
        }

        # Flag if any meaningful entity was found
        result["has_entities"] = any([
            result["dates"], result["times"],
            result["emails"], result["phones"]
        ])

        return result

    # ═══════════════════════════════════════════════════════════════
    # KEYWORD ANALYSIS (collections, sorting, filtering)
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def keyword_frequency(text: str, top_n: int = 10) -> List[Tuple[str, int]]:
        """
        Compute keyword frequency using collections.Counter.

        Args:
            text: Input text to analyze
            top_n: Number of top keywords to return

        Returns:
            List of (keyword, count) tuples sorted by frequency descending
        """
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'shall', 'can',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
            'it', 'its', 'this', 'that', 'these', 'those', 'i', 'me',
            'my', 'we', 'our', 'you', 'your', 'he', 'she', 'they',
            'and', 'or', 'but', 'not', 'so', 'if', 'then', 'else',
        }

        # Tokenize: extract only alphabetic words (lowercase)
        words = re.findall(r'\b[a-zA-Z]{2,}\b', text.lower())
        # Filter out stop words
        filtered = [w for w in words if w not in stop_words]
        # Count and sort
        counter = Counter(filtered)
        return counter.most_common(top_n)

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean input text: normalize whitespace, remove special chars.

        Args:
            text: Raw input text

        Returns:
            Cleaned text string
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        # Remove non-printable characters
        text = re.sub(r'[^\x20-\x7E]', '', text)
        return text
