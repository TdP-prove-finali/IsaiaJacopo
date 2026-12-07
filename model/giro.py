from dataclasses import dataclass, field
import datetime

from model.autista import Autista
from model.indirizzo import Indirizzo


@dataclass
class Giro:
    autista: Autista = None
    data_giro: datetime.date = None
    partenza: Indirizzo = None
    arrivo: Indirizzo = None
    tappe: list = field(default_factory=list)
    carico_kg: float = 0
    carico_stimato: bool = False
    percorso_ottimo: list = field(default_factory=list)
    costo_ottimo: float = 0
    tempo_ottimo: float = 0
    percorso_nn: list = field(default_factory=list)
    costo_nn: float = 0
    tempo_nn: float = 0
    percorso_2opt: list = field(default_factory=list)
    costo_2opt: float = 0
    tempo_2opt: float = 0
    classifica: list = field(default_factory=list)

    def usaRicorsione(self):
        return self.costo_ottimo is not None and len(self.percorso_ottimo) > 0

    def getPercorsoMigliore(self):
        if self.usaRicorsione():
            return self.percorso_ottimo
        if len(self.percorso_2opt) > 0:
            return self.percorso_2opt
        return self.percorso_nn

    def getKm(self):
        if self.usaRicorsione():
            return self.costo_ottimo
        if len(self.percorso_2opt) > 0:
            return self.costo_2opt
        return self.costo_nn

    def getMetodo(self):
        if self.usaRicorsione():
            return "ricorsione con memoizzazione"
        if len(self.percorso_2opt) > 0:
            return "nearest neighbour + 2-opt"
        return "nearest neighbour"

    def getVeicoloConsigliato(self):
        for riga in self.classifica:
            if riga["idoneo"]:
                return riga["veicolo"]
        return None
