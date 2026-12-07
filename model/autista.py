from dataclasses import dataclass


@dataclass
class Autista:
    id_autista: int
    codice_giro: str
    nome: str
    cognome: str
    zona: str
    id_veicolo_vincolato: int
    vincolo_attivo: bool

    def __hash__(self):
        return hash(self.id_autista)

    def __eq__(self, other):
        if not isinstance(other, Autista):
            return False
        return self.id_autista == other.id_autista

    def getZona(self):
        if self.zona is None:
            return "Jolly (tutte le zone)"
        return self.zona

    def haVincolo(self):
        return self.vincolo_attivo and self.id_veicolo_vincolato is not None

    def __str__(self):
        return f"{self.codice_giro} - {self.getZona()}"
