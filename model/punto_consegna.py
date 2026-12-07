from dataclasses import dataclass


@dataclass
class PuntoConsegna:
    id_punto: int
    codice: str
    comune: str
    zona: str
    latitudine: float
    longitudine: float
    deposito: bool

    def __hash__(self):
        return hash(self.id_punto)

    def __eq__(self, other):
        if not isinstance(other, PuntoConsegna):
            return False
        return self.id_punto == other.id_punto

    def __str__(self):
        if self.deposito:
            return f"Deposito ({self.comune})"
        return f"{self.codice} ({self.comune})"
