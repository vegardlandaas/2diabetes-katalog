from __future__ import annotations

import os
from typing import Optional

import anthropic

from lawo_booklet.conventions import LAWO_CONVENTIONS
from lawo_booklet.schema import Booklet

DEFAULT_MODEL = "claude-opus-4-7"


def analyze(
    extracted_text: str,
    *,
    catalog_hint: Optional[str] = None,
    model: str = DEFAULT_MODEL,
    api_key: Optional[str] = None,
    max_tokens: int = 16000,
    use_thinking: bool = True,
) -> Booklet:
    """Send extracted booklet text to Claude and return a structured Booklet.

    The LAWO conventions are sent as a cached system prefix so repeated runs
    against the same model pay ~0.1× input cost for the convention block.
    """
    client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))

    user_prefix = ""
    if catalog_hint:
        user_prefix = (
            f"Catalog number for this booklet is {catalog_hint}. "
            f"Use it for the `catalog` field unless the booklet text explicitly contradicts it.\n\n"
        )

    create_kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "system": [
            {
                "type": "text",
                "text": LAWO_CONVENTIONS,
                "cache_control": {"type": "ephemeral"},
            },
            {
                "type": "text",
                "text": (
                    "Extract the booklet content into the Booklet schema. Preserve "
                    "original-language spelling exactly. Use English text only for "
                    "liner_notes_en and bios."
                ),
            },
        ],
        "messages": [
            {
                "role": "user",
                "content": f"{user_prefix}--- BEGIN EXTRACTED BOOKLET TEXT ---\n\n{extracted_text}\n\n--- END EXTRACTED BOOKLET TEXT ---",
            }
        ],
        "output_format": Booklet,
    }

    if use_thinking:
        create_kwargs["thinking"] = {"type": "adaptive"}

    response = client.messages.parse(**create_kwargs)

    if response.parsed_output is None:
        raise RuntimeError(
            f"Claude did not return a valid Booklet. stop_reason={response.stop_reason}. "
            "Try a higher --max-tokens or inspect the raw response."
        )

    return response.parsed_output
