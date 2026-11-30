from dataclasses import asdict, dataclass


@dataclass
class Season:
    """Represents a football season."""

    year: int

    @property
    def end_year(self) -> int:
        """Return the following calendar year."""

        return self.year + 1

    @property
    def name(self) -> str:
        """Return the formatted season name."""

        return f"{self.year}/{self.end_year % 100:02d}"

    def to_dict(self) -> dict:
        """Convert the Season instance into a dictionary."""

        return asdict(self)

    def __str__(self) -> str:
        """Return the formatted season name."""

        return self.name