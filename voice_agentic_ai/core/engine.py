"""
JARVIS Engine — Core AI Brain with Agentic Workflow
Integrates:
  - Groq LLM (LLaMA 3.3 70B) with function/tool calling
  - RegEx-based pre-processing and intent classification
  - CSV conversation logging
  - Conditional routing (agentic behavior)
"""

import os
import json
import re
from datetime import datetime
from groq import Groq
from core.registry import SkillRegistry
from core.regex_processor import RegExProcessor
from core.conversation_logger import ConversationLogger


class JarvisEngine:
    """
    The brain of JARVIS — processes user queries through a multi-stage pipeline:

    1. RegEx Processing  -> Extract entities, classify intent
    2. Agentic Routing   -> Direct response for simple patterns (greetings, thanks)
    3. LLM Processing    -> Groq API with tool calling for complex queries
    4. Conversation Log  -> Store exchange in CSV
    """

    def __init__(self, registry: SkillRegistry):
        self.registry = registry
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        self.model_name = "llama-3.3-70b-versatile"
        self.regex = RegExProcessor()
        self.logger = ConversationLogger()
        self.history = []  # Added persistent memory for conversations

        # Greeting responses (for direct routing without LLM)
        self._greeting_responses = [
            "Hello! How can I assist you today?",
            "Hi there! What would you like me to do?",
            "Good to see you! How can I help?",
            "Hello! I'm ready for your command.",
            "Hey! What can I do for you?",
        ]
        self._greeting_index = 0

        self.system_instruction = (
            "You are Jarvis, a helpful and precise AI assistant. "
            "Use the provided tools to answer the user's request. "
            "When using tools, output VALID JSON arguments only. "
            "Do NOT output the tool call as XML or with an equals sign. "
            "Just use the standard tool calling format provided by the API. "
            "Keep responses concise and natural — suitable for voice output. "
            "Respond in 1-3 sentences unless the user asks for detail. "
            "Always remember context from previous parts of the conversation."
        )


    # ═══════════════════════════════════════════════════════════════
    # AGENTIC PRE-PROCESSING (Handles simple intents without LLM)
    # ═══════════════════════════════════════════════════════════════

    def _handle_greeting(self, entities: dict) -> str:
        """Generate a greeting response based on time of day."""
        hour = datetime.now().hour
        if hour < 12:
            time_greeting = "Good morning"
        elif hour < 17:
            time_greeting = "Good afternoon"
        else:
            time_greeting = "Good evening"

        response = f"{time_greeting}! How can I assist you?"
        return response

    def _handle_farewell(self) -> str:
        """Generate a farewell response."""
        return "Goodbye! Feel free to call me anytime you need help."

    def _handle_thanks(self) -> str:
        """Generate a thank-you response."""
        return "You're welcome! Let me know if you need anything else."

    # ═══════════════════════════════════════════════════════════════
    # MAIN CONVERSATION PIPELINE
    # ═══════════════════════════════════════════════════════════════

    def run_conversation(self, user_prompt: str) -> str:
        """
        Process a user query through the full agentic pipeline.

        Pipeline:
            1. Clean & extract entities via RegEx
            2. Classify intent
            3. Route: simple patterns -> direct response
                       complex queries -> LLM with tools
            4. Log conversation to CSV
            5. Return response

        Args:
            user_prompt: The cleaned user input (wake word already removed)

        Returns:
            Response string to be spoken/displayed
        """
        # ──── STEP 1: RegEx Processing ────
        entities = self.regex.extract_all(user_prompt)
        intent = entities["intent"]

        print(f"[RegEx] Intent: {intent}")
        if entities["has_entities"]:
            entity_summary = {k: v for k, v in entities.items()
                             if k not in ("intent", "has_entities", "commands", "questions")
                             and v}
            print(f"[RegEx] Entities: {entity_summary}")

        # ──── STEP 2: Agentic Routing ────
        response = None

        # Direct routing for simple patterns (no LLM needed)
        if intent == "greeting" and not entities["commands"]:
            response = self._handle_greeting(entities)
            print("[Agent] Routed: greeting -> direct response")

        elif intent == "farewell":
            response = self._handle_farewell()
            print("[Agent] Routed: farewell -> direct response")

        elif entities["thanks"] and not entities["commands"]:
            response = self._handle_thanks()
            print("[Agent] Routed: thanks -> direct response")

        # ──── STEP 3: LLM Processing (for complex queries) ────
        if response is None:
            # Enrich the prompt with extracted entities for context
            enriched_prompt = self._enrich_prompt(user_prompt, entities)
            response = self._call_llm(enriched_prompt)
            print(f"[Agent] Routed: {intent} -> LLM")

        # ──── STEP 4: Log to CSV ────
        try:
            self.logger.log_conversation(
                user_input=user_prompt,
                ai_response=response if response else "No response",
                intent=intent,
                entities=entities
            )
        except Exception as e:
            print(f"[Logger] Error: {e}")

        return response

    def _enrich_prompt(self, user_prompt: str, entities: dict) -> str:
        """
        Enrich the user prompt with extracted entity context.
        This helps the LLM make better tool-calling decisions.
        """
        context_parts = [user_prompt]

        if entities["dates"]:
            context_parts.append(f"[Extracted dates: {', '.join(entities['dates'])}]")
        if entities["emails"]:
            context_parts.append(f"[Extracted emails: {', '.join(entities['emails'])}]")
        if entities["phones"]:
            context_parts.append(f"[Extracted phones: {', '.join(entities['phones'])}]")
        if entities["times"]:
            context_parts.append(f"[Extracted times: {', '.join(entities['times'])}]")

        # Only append context if we have extra info
        if len(context_parts) > 1:
            return " ".join(context_parts)
        return user_prompt

    # ═══════════════════════════════════════════════════════════════
    # LLM CALL (Groq API with Tool/Function Calling)
    # ═══════════════════════════════════════════════════════════════

    def _call_llm(self, user_prompt: str) -> str:
        """
        Call Groq LLM with tool calling enabled and conversation memory.
        """
        # Maintain sliding window history (last 10 messages)
        if len(self.history) > 10:
            self.history = self.history[-10:]

        messages = [
            {"role": "system", "content": self.system_instruction}
        ]
        
        # Append history
        messages.extend(self.history)
        
        # Append current prompt
        messages.append({"role": "user", "content": user_prompt})

        try:
            tools_schema = self.registry.get_tools_schema()

            completion_kwargs = {
                "model": self.model_name,
                "messages": messages,
                "max_tokens": 300
            }

            if tools_schema:
                completion_kwargs["tools"] = tools_schema
                completion_kwargs["tool_choice"] = "auto"

            response = self.client.chat.completions.create(**completion_kwargs)

        except Exception as e:
            # ──── Error Recovery: Parse failed tool calls ────
            error_str = str(e)
            if "tool_use_failed" in error_str and "failed_generation" in error_str:
                recovered = self._recover_tool_call(error_str)
                if recovered:
                    return recovered

            print(f"Groq API Error: {e}")
            return "I'm having trouble connecting to my brain. Please try again."

        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        # ──── CASE 1: Tool Call (Action) ────
        if tool_calls:
            res_text = self._execute_tool_calls(messages, response_message, tool_calls)
        else:
            # ──── CASE 2: Direct Chat Response ────
            res_text = response_message.content

        # Update history with the current exchange
        self.history.append({"role": "user", "content": user_prompt})
        self.history.append({"role": "assistant", "content": res_text})
        
        return res_text


    def _execute_tool_calls(self, messages, response_message, tool_calls) -> str:
        """Execute tool calls and get final response from LLM."""
        print(f"[LLM] Executing {len(tool_calls)} tool(s)...")
        messages.append(response_message)

        for tool_call in tool_calls:
            function_name = tool_call.function.name
            print(f"[Tool] Calling: {function_name}")

            function_to_call = self.registry.get_function(function_name)

            if not function_to_call:
                res = f"Error: Tool '{function_name}' not found."
                print(f"[Tool] NOT FOUND: {function_name}")
            else:
                try:
                    function_args = json.loads(tool_call.function.arguments)
                    if function_args is None:
                        function_args = {}
                    print(f"[Tool] Args: {function_args}")

                    res = function_to_call(**function_args)
                    print(f"[Tool] Result: {str(res)[:150]}...")
                except json.JSONDecodeError as e:
                    res = f"Error: Invalid tool arguments — {e}"
                except TypeError as e:
                    res = f"Error: Wrong arguments for tool — {e}"
                except Exception as e:
                    res = f"Error executing tool: {e}"
                    print(f"[Tool] Execution Error: {e}")

            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": function_name,
                "content": str(res),
            })

        # Get final spoken response after tool execution
        try:
            second_response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=300
            )
            return second_response.choices[0].message.content
        except Exception as e:
            print(f"[LLM] Second call error: {e}")
            # Return the raw tool result as fallback
            return str(res) if 'res' in dir() else "Task completed."

    def _recover_tool_call(self, error_str: str) -> str:
        """
        Attempt to recover from Groq's tool_use_failed errors.
        Parses the malformed tool call from the error message and executes it directly.
        """
        try:
            # Pattern: <function=NAME{ARGS}</function>
            match = re.search(
                r'<function=(\w+)(?:.*?)(?=\{)(\{.*?\})</function>',
                error_str
            )
            if match:
                func_name = match.group(1)
                func_args_str = match.group(2)
                print(f"[Recovery] Recovered tool call: {func_name}")

                function_to_call = self.registry.get_function(func_name)
                if function_to_call:
                    args = json.loads(func_args_str)
                    res = function_to_call(**args)
                    return str(res)
        except Exception as e:
            print(f"[Recovery] Failed: {e}")
        return None
