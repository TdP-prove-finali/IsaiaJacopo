import datetime
import math
import time
import networkx as nx

from database.DAO import DAO
from model.geocoder import Geocoder
from model.prezzo_gasolio import PrezzoGasolio
from model.indirizzo import Indirizzo
from model.giro import Giro


class Model:
    def __init__(self):
        self._grafo = nx.Graph()
        self._grafoGiro = nx.Graph()
        self._veicoli = []
        self._mappaVeicoli = {}
        self._distanze = {}
        self._arrivo = None
        self._tappe = []
        self._percorsoMigliore = []
        self._costoMigliore = 0
        self._minimoUscente = {}
        self._giroCorrente = None
        self._memo = {}
        self._costiKm = {}
        self._prezzoGasolio = None
        self._giornoPrezzoGasolio = None
        self._furgoniLiberi = []
        self._ignoraVincoli = False
        self._compatibili = {}
        self._giriDaAssegnare = []
        self._assegnazioneMigliore = []
        self._nonAssegnatiMigliore = 0
        self._costoAssegnazioneMigliore = 0
        self.maxTappeRicorsione = 15
        self.maxTappeBacktracking = 9
        self.fattoreStrada = 1.3
        self.viciniPerPunto = 4

    def getVeicoli(self):
        if len(self._veicoli) == 0:
            self._veicoli = DAO.getAllVeicoli()
            self._mappaVeicoli = {}
            for v in self._veicoli:
                self._mappaVeicoli[v.id_veicolo] = v
        return self._veicoli

    def getVeicoloById(self, id_veicolo):
        self.getVeicoli()
        return self._mappaVeicoli.get(id_veicolo)

    def getAutisti(self):
        return DAO.getAllAutisti()

    def getAutistaById(self, id_autista):
        for a in DAO.getAllAutisti():
            if a.id_autista == id_autista:
                return a
        return None

    def getAutistiDisponibili(self, data):
        return DAO.getAutistiDisponibili(data)

    def isAutistaDisponibile(self, autista, data):
        return autista in self.getAutistiDisponibili(data)

    def esisteTarga(self, targa, id_escluso=0):
        return DAO.esisteTarga(targa, id_escluso)

    def esisteCodiceGiro(self, codice_giro, id_escluso=0):
        return DAO.esisteCodiceGiro(codice_giro, id_escluso)

    def aggiungiVeicolo(self, targa, modello, portata_kg, data_immatricolazione):
        esito = DAO.insertVeicolo(targa, modello, portata_kg, data_immatricolazione)
        self._veicoli = []
        return esito

    def modificaVeicolo(self, veicolo, targa, modello, portata_kg, data_immatricolazione):
        esito = DAO.updateVeicolo(veicolo.id_veicolo, targa, modello, portata_kg, data_immatricolazione)
        self._veicoli = []
        return esito

    def eliminaVeicolo(self, veicolo):
        esito = DAO.deleteVeicolo(veicolo.id_veicolo)
        self._veicoli = []
        return esito

    def aggiungiAutista(self, codice_giro, nome, cognome, zona, id_veicolo_vincolato, vincolo_attivo):
        return DAO.insertAutista(codice_giro, nome, cognome, zona, id_veicolo_vincolato, vincolo_attivo)

    def modificaAutista(self, autista, codice_giro, nome, cognome, zona, id_veicolo_vincolato, vincolo_attivo):
        return DAO.updateAutista(autista.id_autista, codice_giro, nome, cognome, zona,
                                 id_veicolo_vincolato, vincolo_attivo)

    def eliminaAutista(self, autista):
        return DAO.deleteAutista(autista.id_autista)

    def getPrezzoGasolio(self):
        oggi = datetime.date.today()
        if self._giornoPrezzoGasolio == oggi:
            return self._prezzoGasolio
        self._giornoPrezzoGasolio = oggi

        ultimo = DAO.getUltimoPrezzoGasolio()
        if ultimo is not None and ultimo[0] == oggi:
            self._prezzoGasolio = {"prezzo": ultimo[1], "data": ultimo[0], "num_prezzi": ultimo[2], "fonte": "oggi"}
            return self._prezzoGasolio

        scaricato = PrezzoGasolio.scaricaMediaPiemonte()
        if scaricato is not None:
            prezzo, numPrezzi = scaricato
            DAO.insertPrezzoGasolio(oggi, prezzo, numPrezzi)
            self._prezzoGasolio = {"prezzo": prezzo, "data": oggi, "num_prezzi": numPrezzi, "fonte": "oggi"}
            return self._prezzoGasolio

        if ultimo is not None:
            self._prezzoGasolio = {"prezzo": ultimo[1], "data": ultimo[0], "num_prezzi": ultimo[2], "fonte": "ultimo"}
            return self._prezzoGasolio

        media = DAO.getPrezzoMedioRifornimenti()
        if media is not None:
            self._prezzoGasolio = {"prezzo": media, "data": None, "num_prezzi": 0, "fonte": "rifornimenti"}
        else:
            self._prezzoGasolio = None
        return self._prezzoGasolio

    def aggiornaPrezzoGasolio(self):
        self._giornoPrezzoGasolio = None
        return self.getPrezzoGasolio()

    def getCostiOperativi(self):
        veicoli = self.getVeicoli()
        prezzoGasolio = self.getPrezzoGasolio()

        carburante = {}
        for id_veicolo, litri, costo, km in DAO.getDatiCarburante():
            carburante[id_veicolo] = (litri, costo, km)

        guasti = {}
        for id_veicolo, numGuasti, costo in DAO.getCostiGuasti():
            guasti[id_veicolo] = (numGuasti, costo)

        scadenze = {}
        for id_veicolo, costo in DAO.getCostiScadenze():
            scadenze[id_veicolo] = costo

        risultato = []
        for v in veicoli:
            litri, costoCarburante, km = carburante.get(v.id_veicolo, (0, 0, 0))
            numGuasti, costoGuasti = guasti.get(v.id_veicolo, (0, 0))
            costoScadenze = scadenze.get(v.id_veicolo, 0)
            totale = costoCarburante + costoGuasti + costoScadenze
            if km > 0:
                consumo = litri / km * 100
                if prezzoGasolio is not None:
                    carburanteKm = litri / km * prezzoGasolio["prezzo"]
                else:
                    carburanteKm = costoCarburante / km
                manutenzioneKm = (costoGuasti + costoScadenze) / km
            else:
                consumo = 0
                carburanteKm = 0
                manutenzioneKm = 0
            costoKm = carburanteKm + manutenzioneKm
            risultato.append({"veicolo": v,
                              "km": km,
                              "consumo": consumo,
                              "carburante": costoCarburante,
                              "scadenze": costoScadenze,
                              "guasti": costoGuasti,
                              "num_guasti": numGuasti,
                              "totale": totale,
                              "costo_km": costoKm,
                              "carburante_km": carburanteKm,
                              "manutenzione_km": manutenzioneKm})
        risultato.sort(key=lambda x: x["costo_km"])
        return risultato

    def getStatoFlotta(self, data):
        veicoli = self.getVeicoli()
        motivi = {}

        for id_veicolo, descrizione in DAO.getVeicoliGuasti(data):
            if id_veicolo not in motivi:
                motivi[id_veicolo] = []
            motivi[id_veicolo].append(f"guasto: {descrizione}")

        for id_veicolo, tipo, scadenza in DAO.getScadenzeSuperate(data):
            if id_veicolo not in motivi:
                motivi[id_veicolo] = []
            motivi[id_veicolo].append(f"{tipo.lower()} scaduta il {scadenza.strftime('%d/%m/%Y')}")

        disponibili = []
        nonDisponibili = []
        for v in veicoli:
            if v.id_veicolo in motivi:
                nonDisponibili.append((v, motivi[v.id_veicolo]))
            else:
                disponibili.append(v)
        return disponibili, nonDisponibili

    def getProssimeScadenze(self, data, giorni):
        self.getVeicoli()
        risultato = []
        for id_veicolo, tipo, scadenza in DAO.getProssimeScadenze(data, giorni):
            if id_veicolo in self._mappaVeicoli:
                risultato.append((self._mappaVeicoli[id_veicolo], tipo, scadenza))
        risultato.sort(key=lambda x: x[2])
        return risultato

    def _creaGrafoBase(self):
        self._grafo.clear()
        mappaPunti = {}
        for p in DAO.getAllPunti():
            self._grafo.add_node(p)
            mappaPunti[p.id_punto] = p

        for id_a, id_b, distanza in DAO.getAllStrade():
            if id_a in mappaPunti and id_b in mappaPunti:
                self._grafo.add_edge(mappaPunti[id_a], mappaPunti[id_b], weight=distanza)

    def _distanzaKm(self, a, b):
        raggio = 6371.0
        lat1 = math.radians(a.latitudine)
        lat2 = math.radians(b.latitudine)
        deltaLat = math.radians(b.latitudine - a.latitudine)
        deltaLon = math.radians(b.longitudine - a.longitudine)
        h = math.sin(deltaLat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(deltaLon / 2) ** 2
        return 2 * raggio * math.asin(math.sqrt(h))

    def trovaIndirizzo(self, testo):
        coordinate = DAO.getCoordinateIndirizzo(testo)
        if coordinate is None:
            coordinate = Geocoder.cerca(testo)
            if coordinate is None:
                return None
            DAO.insertIndirizzo(testo, coordinate[0], coordinate[1])
        return Indirizzo(testo, coordinate[0], coordinate[1])

    def _creaGrafoGiro(self, nuoviPunti):
        if self._grafo.number_of_nodes() == 0:
            self._creaGrafoBase()

        self._grafoGiro = self._grafo.copy()
        for p in nuoviPunti:
            self._grafoGiro.add_node(p)

        for p in nuoviPunti:
            altri = []
            for q in self._grafoGiro.nodes:
                if q != p:
                    altri.append((self._distanzaKm(p, q), q))
            altri.sort(key=lambda x: x[0])
            for distanza, q in altri[:self.viciniPerPunto]:
                self._grafoGiro.add_edge(p, q, weight=distanza * self.fattoreStrada)

            piuVicino = None
            distanzaMinima = float("inf")
            for q in self._grafo.nodes:
                if self._distanzaKm(p, q) < distanzaMinima:
                    distanzaMinima = self._distanzaKm(p, q)
                    piuVicino = q
            self._grafoGiro.add_edge(p, piuVicino, weight=distanzaMinima * self.fattoreStrada)

    def _calcolaDistanze(self, sorgenti):
        self._distanze = {}
        for s in sorgenti:
            self._distanze[s] = nx.single_source_dijkstra_path_length(self._grafoGiro, s, weight="weight")

    def getCostoPercorso(self, percorso):
        costo = 0
        for i in range(len(percorso) - 1):
            costo += self._distanze[percorso[i]][percorso[i + 1]]
        return costo

    def nearestNeighbour(self, partenza, tappe, arrivo):
        percorso = [partenza]
        rimanenti = list(tappe)
        while len(rimanenti) > 0:
            ultimo = percorso[-1]
            prossimo = rimanenti[0]
            for p in rimanenti:
                if self._distanze[ultimo][p] < self._distanze[ultimo][prossimo]:
                    prossimo = p
            percorso.append(prossimo)
            rimanenti.remove(prossimo)
        percorso.append(arrivo)
        return percorso, self.getCostoPercorso(percorso)

    def giroOttimo(self, partenza, tappe, arrivo):
        self._tappe = list(tappe)
        self._arrivo = arrivo
        destinazioni = self._tappe + [arrivo]
        # per ogni punto mi salvo l'arco più corto che esce da lì: da ogni tappa ancora da visitare
        self._minimoUscente = {}
        for p in [partenza] + self._tappe:
            minimo = float("inf")
            for q in destinazioni:
                if q != p and self._distanze[p][q] < minimo:
                    minimo = self._distanze[p][q]
            self._minimoUscente[p] = minimo

        # parto dalla soluzione del nearest neighbour così la potatura funziona fin da subito
        self._percorsoMigliore, self._costoMigliore = self.nearestNeighbour(partenza, self._tappe, arrivo)

        # resto = somma dei minimi uscenti delle tappe non ancora visitate (all'inizio tutte)
        resto = 0
        for p in self._tappe:
            resto += self._minimoUscente[p]
        self._ricorsione([partenza], set(), 0, resto)
        return list(self._percorsoMigliore), self._costoMigliore

    def _ricorsione(self, parziale, visitati, costo, resto):
        # potatura: costo + resto è il minimo che posso ancora ottenere da qui, se è già peggio della soluzione migliore inutile andare avanti
        if costo + resto >= self._costoMigliore:
            return

        # caso terminale: ho visitato tutte le tappe, manca solo l'ultimo tratto fino all'arrivo
        if len(visitati) == len(self._tappe):
            costoTotale = costo + self._distanze[parziale[-1]][self._arrivo]
            if costoTotale < self._costoMigliore:
                self._costoMigliore = costoTotale
                self._percorsoMigliore = parziale + [self._arrivo]
            return

        # provo prima le tappe più vicine: trovo prima soluzioni buone e poto di più
        ultimo = parziale[-1]
        candidati = sorted(self._tappe, key=lambda p: self._distanze[ultimo][p])
        for p in candidati:
            if p not in visitati:
                parziale.append(p)
                visitati.add(p)
                # p ora è visitata, quindi tolgo il suo minimo uscente dal resto
                self._ricorsione(parziale, visitati, costo + self._distanze[ultimo][p],
                                 resto - self._minimoUscente[p])
                # backtracking: tolgo p e provo la prossima
                parziale.pop()
                visitati.remove(p)

    def giroMemo(self, partenza, tappe, arrivo):
        self._arrivo = arrivo
        self._memo = {}
        costo = self._ricorsioneMemo(partenza, frozenset(tappe))

        # la ricorsione restituisce solo i km, il percorso lo ricostruisco seguendo il "prossimo migliore" salvato nella memo per ogni stato
        percorso = [partenza]
        ultimo = partenza
        rimanenti = frozenset(tappe)
        while len(rimanenti) > 0:
            prossimo = self._memo[(ultimo, rimanenti)][1]
            percorso.append(prossimo)
            rimanenti = rimanenti - {prossimo}
            ultimo = prossimo
        percorso.append(arrivo)
        return percorso, costo

    # restituisce i km minimi per partire da "ultimo", passare da tutte le tappe "rimanenti" e finire all'arrivo.
    # il risultato dipende solo da dove sono e da cosa mi manca, non dall'ordine con cui ci sono arrivato,
    # quindi lo salvo nella memo e se ricapito nello stesso stato non lo ricalcolo
    # (stati possibili circa n * 2^n invece di n! ordini)
    def _ricorsioneMemo(self, ultimo, rimanenti):
        # caso terminale: nessuna tappa rimasta, vado diretto all'arrivo
        if len(rimanenti) == 0:
            return self._distanze[ultimo][self._arrivo]

        # frozenset perché la chiave del dizionario deve essere immutabile (un set normale non va bene)
        chiave = (ultimo, rimanenti)
        if chiave in self._memo:
            return self._memo[chiave][0]

        costoMigliore = float("inf")
        prossimoMigliore = None
        # provo ogni tappa come prossima: km fino a lei + il meglio che posso fare da lì in poi
        for p in rimanenti:
            costo = self._distanze[ultimo][p] + self._ricorsioneMemo(p, rimanenti - {p})
            if costo < costoMigliore:
                costoMigliore = costo
                prossimoMigliore = p

        self._memo[chiave] = (costoMigliore, prossimoMigliore)
        return costoMigliore

    def calcolaGiro(self, autista, data, testoPartenza, testoArrivo, righe, carico, ignoraVincolo):
        self._giroCorrente = None
        nonTrovati = []

        partenza = self.trovaIndirizzo(testoPartenza)
        if partenza is None:
            nonTrovati.append(testoPartenza)
        arrivo = self.trovaIndirizzo(testoArrivo)
        if arrivo is None:
            nonTrovati.append(testoArrivo)

        tappe = []
        for testo in righe:
            if testo == testoPartenza or testo == testoArrivo:
                continue
            indirizzo = self.trovaIndirizzo(testo)
            if indirizzo is None:
                nonTrovati.append(testo)
            elif indirizzo not in tappe:
                tappe.append(indirizzo)

        if len(nonTrovati) > 0 or len(tappe) == 0:
            return None, nonTrovati

        nuoviPunti = [partenza]
        if arrivo not in nuoviPunti:
            nuoviPunti.append(arrivo)
        nuoviPunti.extend(tappe)
        self._creaGrafoGiro(nuoviPunti)
        self._calcolaDistanze([partenza] + tappe)

        giro = Giro(autista=autista, data_giro=data, partenza=partenza, arrivo=arrivo, tappe=tappe)
        if carico is None:
            giro.carico_kg = len(tappe) * DAO.getPesoMedioConsegna()
            giro.carico_stimato = True
        else:
            giro.carico_kg = carico

        inizio = time.perf_counter()
        giro.percorso_nn, giro.costo_nn = self.nearestNeighbour(partenza, tappe, arrivo)
        giro.tempo_nn = time.perf_counter() - inizio

        inizio = time.perf_counter()
        giro.percorso_2opt, giro.costo_2opt = self.dueOpt(giro.percorso_nn)
        giro.tempo_2opt = time.perf_counter() - inizio

        if len(tappe) <= self.maxTappeRicorsione:
            inizio = time.perf_counter()
            giro.percorso_ottimo, giro.costo_ottimo = self.giroMemo(partenza, tappe, arrivo)
            giro.tempo_ottimo = time.perf_counter() - inizio
        else:
            giro.percorso_ottimo = []
            giro.costo_ottimo = None

        giro.classifica = self.getClassificaFurgoni(giro, ignoraVincolo)
        self._giroCorrente = giro
        return giro, []

    def getClassificaFurgoni(self, giro, ignoraVincolo):
        disponibili, nonDisponibili = self.getStatoFlotta(giro.data_giro)

        occupati = {}
        for id_veicolo, codice in DAO.getVeicoliOccupati(giro.data_giro, giro.autista.id_autista):
            occupati[id_veicolo] = codice

        costi = {}
        for riga in self.getCostiOperativi():
            costi[riga["veicolo"]] = riga

        classifica = []
        for v in disponibili:
            dati = costi.get(v)
            if dati is None:
                carburanteKm = 0
                consumo = 0
            else:
                carburanteKm = dati["carburante_km"]
                consumo = dati["consumo"]

            nota = ""
            if v.id_veicolo in occupati:
                nota = f"già usato dal giro {occupati[v.id_veicolo]}"
            elif v.portata_kg < giro.carico_kg:
                nota = "portata insufficiente"
            elif giro.autista.haVincolo() and not ignoraVincolo and v.id_veicolo != giro.autista.id_veicolo_vincolato:
                nota = "il giro è vincolato a un altro furgone"

            classifica.append({"veicolo": v,
                               "consumo": consumo,
                               "carburante_km": carburanteKm,
                               "costo_stimato": giro.getKm() * carburanteKm,
                               "idoneo": nota == "",
                               "nota": nota})

        classifica.sort(key=lambda x: (not x["idoneo"], x["costo_stimato"]))
        return classifica

    def getAvvisi(self, giro, ignoraVincolo):
        avvisi = []
        if not self.isAutistaDisponibile(giro.autista, giro.data_giro):
            avvisi.append(f"l'autista del giro {giro.autista.codice_giro} risulta assente il "
                          f"{giro.data_giro.strftime('%d/%m/%Y')}")
        if giro.autista.haVincolo() and not ignoraVincolo:
            vincolato = self.getVeicoloById(giro.autista.id_veicolo_vincolato)
            presente = False
            for riga in giro.classifica:
                if riga["veicolo"] == vincolato and riga["idoneo"]:
                    presente = True
            if not presente:
                avvisi.append(f"il furgone vincolato {vincolato} non è utilizzabile: "
                              f"spunta 'Ignora vincolo furgone' per scegliere un altro mezzo")
        if giro.getVeicoloConsigliato() is None:
            avvisi.append("nessun furgone disponibile è adatto a questo giro")
        return avvisi

    def getCostoStimato(self, giro, veicolo):
        for riga in giro.classifica:
            if riga["veicolo"] == veicolo:
                return riga["costo_stimato"]
        return 0

    def salvaGiro(self, giro, veicolo):
        percorso = giro.getPercorsoMigliore()
        tappe = []
        for p in percorso[1:-1]:
            tappe.append(p.testo)
        if veicolo is None:
            idVeicolo = None
            costo = 0
        else:
            idVeicolo = veicolo.id_veicolo
            costo = self.getCostoStimato(giro, veicolo)
        return DAO.insertGiroSalvato(giro.autista.id_autista, giro.data_giro, giro.partenza.testo,
                                     giro.arrivo.testo, idVeicolo, round(giro.carico_kg, 1),
                                     round(giro.getKm(), 2), round(costo, 2), giro.getMetodo(), tappe)

    def esisteGiroSalvato(self, autista, data):
        return DAO.getIdGiroSalvato(autista.id_autista, data) is not None

    def getGiriSalvati(self):
        mappaAutisti = {}
        for a in DAO.getAllAutisti():
            mappaAutisti[a.id_autista] = a
        self.getVeicoli()
        return DAO.getGiriSalvati(mappaAutisti, self._mappaVeicoli)

    def eliminaGiroSalvato(self, giroSalvato):
        return DAO.deleteGiroSalvato(giroSalvato.id_giro)

    def aggiornaCarico(self, giroSalvato, carico):
        veicolo = giroSalvato.veicolo
        furgoneTolto = veicolo is not None and veicolo.portata_kg < carico
        if veicolo is None or furgoneTolto:
            idVeicolo = None
            costo = 0
        else:
            idVeicolo = veicolo.id_veicolo
            costo = giroSalvato.costo_stimato
        esito = DAO.updateCaricoGiro(giroSalvato.id_giro, round(carico, 1), idVeicolo, costo)
        return esito, furgoneTolto

    def getCostoOperativoGiro(self, giroSalvato):
        if giroSalvato.veicolo is None:
            return None
        for riga in self.getCostiOperativi():
            if riga["veicolo"] == giroSalvato.veicolo:
                carburante = giroSalvato.km * riga["carburante_km"]
                totale = giroSalvato.km * riga["costo_km"]
                prezzoGasolio = self.getPrezzoGasolio()
                if prezzoGasolio is None:
                    prezzo = 0
                else:
                    prezzo = prezzoGasolio["prezzo"]
                return {"consumo": riga["consumo"],
                        "prezzo_gasolio": prezzo,
                        "litri": giroSalvato.km * riga["consumo"] / 100,
                        "carburante_km": riga["carburante_km"],
                        "costo_km": riga["costo_km"],
                        "carburante": carburante,
                        "manutenzione": totale - carburante,
                        "totale": totale}
        return None

    def _getCostiCarburanteKm(self):
        costi = {}
        for riga in self.getCostiOperativi():
            costi[riga["veicolo"]] = riga["carburante_km"]
        return costi

    def _puoPortare(self, giroSalvato, veicolo, ignoraVincoli):
        if veicolo.portata_kg < giroSalvato.carico_kg:
            return False
        if giroSalvato.autista.haVincolo() and not ignoraVincoli:
            return veicolo.id_veicolo == giroSalvato.autista.id_veicolo_vincolato
        return True

    def calcolaAssegnazione(self, data, ignoraVincoli):
        giri = []
        for g in self.getGiriSalvati():
            if g.data_giro == data:
                giri.append(g)
        if len(giri) == 0:
            return None

        disponibili, nonDisponibili = self.getStatoFlotta(data)
        self._costiKm = self._getCostiCarburanteKm()
        self._furgoniLiberi = disponibili
        self._ignoraVincoli = ignoraVincoli

        self._compatibili = {}
        for g in giri:
            self._compatibili[g] = []
            for v in disponibili:
                if self._puoPortare(g, v, ignoraVincoli):
                    self._compatibili[g].append(v)
            self._compatibili[g].sort(key=lambda v: g.km * self._costiKm.get(v, 0))
        # metto per primi i giri con meno furgoni compatibili: sono i più difficili da coprire,
        # se li sistemo subito i rami senza soluzione si chiudono prima
        self._giriDaAssegnare = sorted(giri, key=lambda g: len(self._compatibili[g]))

        self._assegnazioneMigliore = [None] * len(self._giriDaAssegnare)
        self._nonAssegnatiMigliore = len(self._giriDaAssegnare) + 1
        self._costoAssegnazioneMigliore = float("inf")
        self._ricorsioneAssegnazione(0, [], set(), 0, 0)

        costoAttuale = 0
        costoNuovo = 0
        righe = []
        for i in range(len(self._giriDaAssegnare)):
            g = self._giriDaAssegnare[i]
            nuovo = self._assegnazioneMigliore[i]
            if g.veicolo is not None:
                costoVecchio = g.km * self._costiKm.get(g.veicolo, 0)
                costoAttuale += costoVecchio
            else:
                costoVecchio = None
            if nuovo is not None:
                costoProposto = g.km * self._costiKm.get(nuovo, 0)
                costoNuovo += costoProposto
                motivo = ""
            else:
                costoProposto = None
                motivo = self._motivoNonAssegnato(g)
            righe.append({"giro": g,
                          "attuale": g.veicolo,
                          "costo_attuale": costoVecchio,
                          "attuale_valido": g.veicolo in self._compatibili[g],
                          "proposto": nuovo,
                          "costo_proposto": costoProposto,
                          "motivo": motivo})
        righe.sort(key=lambda r: r["giro"].autista.codice_giro)

        return {"righe": righe,
                "costo_attuale": costoAttuale,
                "costo_nuovo": costoNuovo,
                "non_assegnati": self._nonAssegnatiMigliore}

    # per ogni giro (in ordine di indice) scelgo un furgone libero oppure lo lascio senza.
    def _ricorsioneAssegnazione(self, indice, parziale, usati, costo, nonAssegnati):
        # potatura: ho già più giri scoperti della soluzione migliore, non può migliorare
        if nonAssegnati > self._nonAssegnatiMigliore:
            return
        # stessi giri scoperti ma costo già uguale o più alto: anche qui inutile continuare
        if nonAssegnati == self._nonAssegnatiMigliore and costo >= self._costoAssegnazioneMigliore:
            return

        # caso terminale: tutti i giri decisi, se sono arrivato qui è per forza migliore (vedi controlli sopra)
        if indice == len(self._giriDaAssegnare):
            self._nonAssegnatiMigliore = nonAssegnati
            self._costoAssegnazioneMigliore = costo
            self._assegnazioneMigliore = list(parziale)
            return

        # provo tutti i furgoni compatibili non ancora usati (sono ordinati dal più economico)
        giro = self._giriDaAssegnare[indice]
        for v in self._compatibili[giro]:
            if v not in usati:
                parziale.append(v)
                usati.add(v)
                self._ricorsioneAssegnazione(indice + 1, parziale, usati,
                                             costo + giro.km * self._costiKm.get(v, 0), nonAssegnati)
                parziale.pop()
                usati.remove(v)

        # ultima possibilità: il giro resta senza furgone (serve se i furgoni non bastano per tutti)
        parziale.append(None)
        self._ricorsioneAssegnazione(indice + 1, parziale, usati, costo, nonAssegnati + 1)
        parziale.pop()

    def _motivoNonAssegnato(self, giroSalvato):
        if giroSalvato.autista.haVincolo() and not self._ignoraVincoli:
            vincolato = self.getVeicoloById(giroSalvato.autista.id_veicolo_vincolato)
            if vincolato not in self._furgoniLiberi:
                return f"il furgone vincolato {vincolato} non è disponibile"
            if vincolato.portata_kg < giroSalvato.carico_kg:
                return f"il furgone vincolato {vincolato} non porta {giroSalvato.carico_kg:.0f} kg"
            return f"il furgone vincolato {vincolato} serve a un altro giro vincolato"
        if len(self._compatibili[giroSalvato]) == 0:
            return f"nessun furgone disponibile porta {giroSalvato.carico_kg:.0f} kg"
        return "i furgoni adatti servono agli altri giri"

    def salvaAssegnazione(self, risultato):
        assegnazioni = []
        for r in risultato["righe"]:
            if r["proposto"] is None:
                assegnazioni.append((r["giro"].id_giro, None, 0))
            else:
                assegnazioni.append((r["giro"].id_giro, r["proposto"].id_veicolo, round(r["costo_proposto"], 2)))
        return DAO.updateFurgoniGiri(assegnazioni)

    # 2-opt: parto dal percorso del nearest neighbour e provo a togliere due tratti (a-b e c-d)
    # sostituendoli con a-c e b-d. se così si accorcia, giro al contrario la parte da b a c.
    # continuo finché un giro intero non trova più miglioramenti
    def dueOpt(self, percorso):
        migliore = list(percorso)
        migliorato = True
        while migliorato:
            migliorato = False
            # i parte da 1 e j arriva al penultimo: partenza e arrivo non si spostano
            for i in range(1, len(migliore) - 2):
                for j in range(i + 1, len(migliore) - 1):
                    a = migliore[i - 1]
                    b = migliore[i]
                    c = migliore[j]
                    d = migliore[j + 1]
                    # km dopo lo scambio - km prima: se è negativa conviene
                    differenza = (self._distanze[a][c] + self._distanze[b][d]
                                  - self._distanze[a][b] - self._distanze[c][d])
                    # uso -0.000001 invece di 0 per gli errori di arrotondamento dei float, altrimenti rischia di scambiare all'infinito due percorsi lunghi uguali
                    if differenza < -0.000001:
                        migliore[i:j + 1] = migliore[i:j + 1][::-1]
                        migliorato = True
        return migliore, self.getCostoPercorso(migliore)

    def _scarto(self, costo, riferimento):
        if riferimento is None or riferimento <= 0:
            return None
        return (costo - riferimento) / riferimento * 100

    def confrontaAlgoritmi(self):
        giro = self._giroCorrente
        if giro is None:
            return []

        risultati = []
        for n in range(1, len(giro.tappe) + 1):
            tappe = giro.tappe[:n]

            inizio = time.perf_counter()
            percorsoNN, costoNN = self.nearestNeighbour(giro.partenza, tappe, giro.arrivo)
            tempoNN = time.perf_counter() - inizio

            inizio = time.perf_counter()
            percorso2opt, costo2opt = self.dueOpt(percorsoNN)
            tempo2opt = time.perf_counter() - inizio + tempoNN

            if n <= self.maxTappeRicorsione:
                inizio = time.perf_counter()
                percorsoOttimo, costoOttimo = self.giroMemo(giro.partenza, tappe, giro.arrivo)
                tempoOttimo = time.perf_counter() - inizio
            else:
                costoOttimo = None
                tempoOttimo = None

            if n <= self.maxTappeBacktracking:
                inizio = time.perf_counter()
                self.giroOttimo(giro.partenza, tappe, giro.arrivo)
                tempoBacktracking = time.perf_counter() - inizio
            else:
                tempoBacktracking = None

            risultati.append({"n": n,
                              "costo_ottimo": costoOttimo,
                              "tempo_ottimo": tempoOttimo,
                              "tempo_backtracking": tempoBacktracking,
                              "costo_nn": costoNN,
                              "tempo_nn": tempoNN,
                              "costo_2opt": costo2opt,
                              "tempo_2opt": tempo2opt,
                              "scarto_nn": self._scarto(costoNN, costoOttimo),
                              "scarto_2opt": self._scarto(costo2opt, costoOttimo)})
        return risultati
