from dataclasses import dataclass


@dataclass
class Indirizzo:
    testo: str
    latitudine: float
    longitudine: float

    def __hash__(self):
        return hash(self.testo)

    def __eq__(self, other):
        if not isinstance(other, Indirizzo):
            return False
        return self.testo == other.testo

    def __str__(self):
        return self.testo
