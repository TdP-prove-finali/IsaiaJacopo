import json
import urllib.request


class PrezzoGasolio:
    idPiemonte = 13

    @staticmethod
    def scaricaMediaPiemonte():
        corpo = json.dumps({"region": PrezzoGasolio.idPiemonte,
                            "province": None,
                            "town": None,
                            "fuelType": "2-1"}).encode("utf-8")
        url = "https://carburanti.mise.gov.it/ospzApi/search/area"
        richiesta = urllib.request.Request(url, data=corpo, method="POST",
                                           headers={"Content-Type": "application/json",
                                                    "User-Agent": "VencoTrasporti-tesi/1.0"})
        try:
            risposta = urllib.request.urlopen(richiesta, timeout=20)
            risultati = json.loads(risposta.read().decode("utf-8"))
        except Exception as e:
            print(f"Errore nello scaricamento del prezzo del gasolio: {e}")
            return None

        if not risultati.get("success", False):
            return None

        prezzi = []
        for distributore in risultati.get("results", []):
            for carburante in distributore.get("fuels", []):
                if carburante.get("name") == "Gasolio" and carburante.get("isSelf") and carburante.get("price", 0) > 0:
                    prezzi.append(float(carburante["price"]))

        if len(prezzi) == 0:
            return None
        return sum(prezzi) / len(prezzi), len(prezzi)
