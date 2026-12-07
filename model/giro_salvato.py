from dataclasses import dataclass, field
import datetime
import urllib.parse

from model.autista import Autista
from model.veicolo import Veicolo


@dataclass
class GiroSalvato:
    id_giro: int
    autista: Autista
    data_giro: datetime.date
    partenza: str
    arrivo: str
    veicolo: Veicolo
    carico_kg: float
    km: float
    costo_stimato: float
    metodo: str
    tappe: list = field(default_factory=list)

    def __hash__(self):
        return hash(self.id_giro)

    def __eq__(self, other):
        if not isinstance(other, GiroSalvato):
            return False
        return self.id_giro == other.id_giro

    def __str__(self):
        return f"{self.data_giro.strftime('%d/%m/%Y')} - {self.autista.codice_giro} ({len(self.tappe)} tappe)"

    def _nomePunto(self, indice, totale):
        if indice < 0:
            return "posizione attuale"
        if indice == totale - 1:
            return "arrivo"
        return f"fermata {indice + 1}"

    def getLinksMaps(self):
        punti = self.tappe + [self.arrivo]
        tratti = [(-1, min(9, len(punti) - 1))]
        while tratti[-1][1] < len(punti) - 1:
            inizio = tratti[-1][1]
            tratti.append((inizio, min(inizio + 10, len(punti) - 1)))

        links = []
        for k in range(len(tratti)):
            inizio, fine = tratti[k]
            parametri = {"api": 1,
                         "destination": punti[fine],
                         "travelmode": "driving"}
            if inizio >= 0:
                parametri["origin"] = punti[inizio]
            if fine - inizio > 1:
                parametri["waypoints"] = "|".join(punti[inizio + 1:fine])
            url = "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(parametri)
            if len(tratti) == 1:
                descrizione = "Giro completo dalla posizione attuale"
            else:
                descrizione = (f"Parte {k + 1} di {len(tratti)}: {self._nomePunto(inizio, len(punti))} - "
                               f"{self._nomePunto(fine, len(punti))}")
            links.append((descrizione, url))
        return links

    def getTesto(self):
        righe = [f"Giro {self.autista.codice_giro} del {self.data_giro.strftime('%d/%m/%Y')}"]
        righe.append(f"Zona: {self.autista.getZona()}")
        righe.append(f"Autista: {self.autista.nome} {self.autista.cognome}")
        if self.veicolo is not None:
            righe.append(f"Furgone: {self.veicolo}")
        else:
            righe.append("Furgone: non assegnato")
        righe.append(f"Carico: {self.carico_kg:.0f} kg - Percorso: {self.km:.1f} km")
        righe.append("")
        righe.append(f"Partenza: {self.partenza}")
        for i in range(len(self.tappe)):
            righe.append(f"{i + 1}. {self.tappe[i]}")
        righe.append(f"Arrivo: {self.arrivo}")
        return "\n".join(righe)
