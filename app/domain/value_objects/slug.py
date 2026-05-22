from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Slug:
    """Slug для URL (value object)"""
    value: str

    def __post_init__(self):
        if not self._is_valid(self.value):
            raise ValueError(f"Invalid slug format: {self.value}")

    @staticmethod
    def _is_valid(slug: str) -> bool:
        pattern = r'^[a-z0-9]+(?:-[a-z0-9]+)*$'
        return bool(re.match(pattern, slug))

    @staticmethod
    def from_title(title: str) -> 'Slug':
        """Генерация slug из заголовка"""
        slug = title.lower()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[-\s]+', '-', slug)
        slug = slug.strip('-')
        # Ограничиваем длину
        if len(slug) > 50:
            slug = slug[:50]
        return Slug(slug)

    def __str__(self) -> str:
        return self.value