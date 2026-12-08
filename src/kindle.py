import logging
import re
from pathlib import Path

class kindle:
    META_PATTERN = re.compile(
        r"^- Your (?P<type>\w+) on "
        r"(?:page (?P<page>[\w-]+))?"
        r"(?: \| )?"
        r"(?:Location (?P<location>[\d-]+))?"
        r" \| Added on (?P<date>.+)$"
    )

    @staticmethod
    def parse_kindle_clippings(file_path: str) -> list[dict]:
        text = Path(file_path).read_text(encoding="utf-8-sig")
        raw_blocks = text.split("==========")
        clippings = []

        for block in raw_blocks:
            lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
            if len(lines) < 2:
                continue

            title_line = lines[0]
            meta_line = lines[1]
            content = "\n".join(lines[2:]) if len(lines) >= 3 else ""

            match = kindle.META_PATTERN.match(meta_line)
            if match:
                record = match.groupdict()
                record["book"] = title_line
                record["content"] = content
                clippings.append(record)
            else:
                print(f"Skipped unrecognized format: {meta_line}")

        return clippings