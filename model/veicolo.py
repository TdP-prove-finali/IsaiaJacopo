from dataclasses import dataclass
import datetime


@dataclass
class Veicolo:
    id_veicolo: int
    targa: str
    modello: str
    portata_kg: int
    data_immatricolazione: datetime.date

    def __hash__(self):
        return hash(self.id_veicolo)

    def __eq__(self, other):
        if not isinstance(other, Veicolo):
            return False
        return self.id_veicolo == other.id_veicolo

    def __str__(self):
        return f"{self.targa} - {self.modello}"
