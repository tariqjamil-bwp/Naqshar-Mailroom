import re
from pathlib import Path

LINK_PATTERN = re.compile(r"\]\((https?://[^)\s]*)\)")


class Issue:
    def __init__(self, text: str) -> None:
        self.text = text

    @classmethod
    def from_file(cls, path: Path) -> "Issue":
        return cls(path.read_text(encoding="utf-8"))

    @property
    def subject(self) -> str:
        return self._header("Subject:")

    @property
    def preview(self) -> str:
        return self._header("Preview:")

    @property
    def body(self) -> str:
        parts = self.text.split("\n\n", 1)
        return parts[1] if len(parts) == 2 else ""

    @property
    def links(self) -> list[str]:
        return LINK_PATTERN.findall(self.text)

    def personalize(self, first_name: str) -> str:
        return self.text.replace("{{first_name}}", first_name)

    def _header(self, name: str) -> str:
        for line in self.text.splitlines():
            if line.startswith(name):
                return line.removeprefix(name).strip()
        return ""
