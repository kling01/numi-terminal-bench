"""Successor adapter that preserves provider-issued continuation state.

The frozen v1 supplies budgets, payloads, tools, image delivery, credentials,
transport, and artifact handling. Only assistant-history assembly changes.
Responses output items are opaque replay data; do not interpret their reasoning.

Protocol references (checked 2026-12-04):
https://developers.openai.com/api/docs/guides/reasoning
https://api-docs.deepseek.com/guides/thinking_mode/
"""
from __future__ import annotations

from copy import deepcopy

from .numi_terminal_agent import NumiVisionTerminalAgent


class NumiVisionTerminalAgentV2(NumiVisionTerminalAgent):
    """v1 execution policy with lossless Responses continuation state."""

    @staticmethod
    def name() -> str:
        return 'numi-vision-terminal-v2'

    def version(self) -> str:
        return '0.2.0'

    def _append_assistant(self, history: list[dict], body: dict) -> list[dict] | None:
        if self.protocol == 'responses':
            if body.get('status') != 'completed':
                self.status = 'provider_incomplete'
                return None
            output = body.get('output', [])
            calls = [
                {'id': item['call_id'], 'name': item['name'], 'arguments': item['arguments']}
                for item in output if item.get('type') == 'function_call'
            ]
            # The Responses contract requires the original input and every output
            # item in their original order. Preserve IDs, assistant phase, content,
            # and opaque encrypted reasoning, then let v1 append tool outputs.
            history.extend(deepcopy(output))
            return calls

        calls = super()._append_assistant(history, body)
        if calls is not None:
            message = body.get('choices', [{}])[0].get('message', {})
            # DeepSeek's documented Chat tool loop requires this returned field
            # on all subsequent requests. Do not invent it or enable thinking.
            if 'reasoning_content' in message:
                history[-1]['reasoning_content'] = deepcopy(message['reasoning_content'])
        return calls
