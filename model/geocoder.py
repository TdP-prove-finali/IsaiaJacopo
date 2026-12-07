import json
import time
import urllib.parse
import urllib.request


class Geocoder:
    _ultimaRichiesta = 0

    @staticmethod
    def cerca(testo):
        attesa = 1.1 - (time.time() - Geocoder._ultimaRichiesta)
        if attesa > 0:
            time.sleep(attesa)

        parametri = urllib.parse.urlencode({"q": testo,
                                            "format": "json",
                                            "limit": 1,
                                            "countrycodes": "it"})
        url = "https://nominatim.openstreetmap.org/search?" + parametri
        richiesta = urllib.request.Request(url, headers={"User-Agent": "VencoTrasporti-tesi/1.0"})
        try:
            risposta = urllib.request.urlopen(richiesta, timeout=15)
            risultati = json.loads(risposta.read().decode("utf-8"))
        except Exception as e:
            print(f"Errore nella ricerca di {testo}: {e}")
            return None
        finally:
            Geocoder._ultimaRichiesta = time.time()

        if len(risultati) == 0:
            return None
        return float(risultati[0]["lat"]), float(risultati[0]["lon"])
