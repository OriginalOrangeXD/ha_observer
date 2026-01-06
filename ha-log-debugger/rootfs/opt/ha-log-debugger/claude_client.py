"""
Claude Debugger - Interfaces with Anthropic API for AI-powered log analysis and debugging.
"""

import os
import logging
from typing import Dict, Any, Optional
from anthropic import Anthropic

logger = logging.getLogger(__name__)


class ClaudeDebugger:
    """Sends logs to Claude for AI-powered debugging analysis."""

    def __init__(self):
        self.api_key = os.environ.get('ANTHROPIC_API_KEY', '')
        self.client = None

        if self.api_key:
            try:
                self.client = Anthropic(api_key=self.api_key)
                logger.info("Claude API client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Claude client: {e}")

    def is_configured(self) -> bool:
        """Check if the Claude API is properly configured."""
        return bool(self.api_key and self.client)

    def analyze_logs(
        self,
        addon_name: str,
        logs: str,
        context: str = '',
        error_description: str = ''
    ) -> Dict[str, Any]:
        """
        Send logs to Claude for analysis and debugging recommendations.

        Args:
            addon_name: Name of the addon being debugged
            logs: The log content to analyze
            context: Additional context about the issue
            error_description: Description of the error or problem

        Returns:
            Dict containing the analysis results
        """
        if not self.is_configured():
            return {
                'success': False,
                'error': 'Claude API not configured. Please set your Anthropic API key.',
                'analysis': None
            }

        # Build the prompt
        system_prompt = """You are an expert Home Assistant debugging assistant. Your role is to analyze logs from Home Assistant addons and provide clear, actionable debugging advice.

When analyzing logs:
1. Identify any errors, warnings, or anomalies
2. Determine the root cause if possible
3. Provide specific, actionable steps to resolve issues
4. Reference relevant Home Assistant documentation when applicable
5. Suggest configuration changes if needed
6. Note any patterns that might indicate recurring issues

Format your response as:
- **Summary**: Brief overview of what you found
- **Issues Identified**: List of problems found in the logs
- **Root Cause Analysis**: Explanation of why these issues are occurring
- **Recommended Actions**: Step-by-step fixes
- **Additional Notes**: Any other relevant observations

Be concise but thorough. Focus on practical solutions."""

        user_message = f"""Please analyze the following logs from the Home Assistant addon "{addon_name}".

"""

        if error_description:
            user_message += f"""**Error Description from User:**
{error_description}

"""

        if context:
            user_message += f"""**Additional Context:**
{context}

"""

        user_message += f"""**Addon Logs:**
```
{logs}
```

Please provide your analysis and debugging recommendations."""

        try:
            logger.info(f"Sending logs for {addon_name} to Claude for analysis")

            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ]
            )

            # Extract the response content
            analysis_text = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    analysis_text += block.text

            logger.info(f"Successfully received analysis for {addon_name}")

            return {
                'success': True,
                'analysis': analysis_text,
                'model': response.model,
                'usage': {
                    'input_tokens': response.usage.input_tokens,
                    'output_tokens': response.usage.output_tokens
                }
            }

        except Exception as e:
            logger.error(f"Error calling Claude API: {e}")
            return {
                'success': False,
                'error': str(e),
                'analysis': None
            }

    def chat_about_logs(
        self,
        addon_name: str,
        logs: str,
        conversation_history: list,
        user_message: str
    ) -> Dict[str, Any]:
        """
        Continue a conversation about logs with Claude.

        Args:
            addon_name: Name of the addon being discussed
            logs: The log content
            conversation_history: Previous messages in the conversation
            user_message: The new message from the user

        Returns:
            Dict containing Claude's response
        """
        if not self.is_configured():
            return {
                'success': False,
                'error': 'Claude API not configured',
                'response': None
            }

        system_prompt = f"""You are a Home Assistant debugging assistant. You are helping debug logs from the "{addon_name}" addon.

The logs being discussed:
```
{logs[:10000]}  # Limit log size for context
```

Provide helpful, specific advice for Home Assistant configuration and troubleshooting."""

        try:
            # Build messages list
            messages = conversation_history + [
                {"role": "user", "content": user_message}
            ]

            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2048,
                system=system_prompt,
                messages=messages
            )

            response_text = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    response_text += block.text

            return {
                'success': True,
                'response': response_text,
                'usage': {
                    'input_tokens': response.usage.input_tokens,
                    'output_tokens': response.usage.output_tokens
                }
            }

        except Exception as e:
            logger.error(f"Error in chat with Claude: {e}")
            return {
                'success': False,
                'error': str(e),
                'response': None
            }
