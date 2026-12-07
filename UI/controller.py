import datetime
import os
import flet as ft

from UI.pdf_giro import PdfGiro


class Controller:
    def __init__(self, view, model):
        self._view = view
        self._model = model
        self._giorniSettimana = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"]
        self._mappaGiri = {}
        self._giroCalcolato = None
        self._mappaGiriSalvati = {}
        self._giroSalvatoSelezionato = None
        self._assegnazioneProposta = None
        self._veicoloSelezionato = None
        self._autistaSelezionato = None

    def fillDDGiro(self):
        autisti = self._model.getAutisti()
        self._mappaGiri = {}
        self._view._ddGiro.options.clear()
        for a in autisti:
            self._mappaGiri[str(a.id_autista)] = a
            self._view._ddGiro.options.append(ft.dropdown.Option(key=str(a.id_autista), text=a.codice_giro))

    def handleSelezionaGiro(self, e):
        chiave = self._view._ddGiro.value
        if not chiave or chiave not in self._mappaGiri:
            self._view._txtZonaGiro.value = ""
        else:
            autista = self._mappaGiri[chiave]
            self._view._txtZonaGiro.value = f"{autista.getZona()} - {autista.nome} {autista.cognome}"
        self._view.update_page()

    def fillDDData(self, dropdown):
        oggi = datetime.date.today()
        dropdown.options.clear()
        for i in range(31):
            giorno = oggi + datetime.timedelta(days=i)
            testo = f"{self._giorniSettimana[giorno.weekday()]} {giorno.strftime('%d/%m/%Y')}"
            dropdown.options.append(ft.dropdown.Option(key=giorno.isoformat(), text=testo))
        dropdown.value = oggi.isoformat()

    def _leggiData(self, dropdown):
        if not dropdown.value:
            self._view.create_alert("Seleziona una data!")
            return None
        try:
            data = datetime.date.fromisoformat(dropdown.value)
        except ValueError:
            self._view.create_alert("Data non valida!")
            return None
        if data < datetime.date.today():
            self._view.create_alert("Non puoi pianificare un giro per un giorno già passato!")
            return None
        return data

    def fillPrezzoGasolio(self):
        try:
            prezzo = self._model.getPrezzoGasolio()
        except Exception as ex:
            print(f"Errore nella lettura del prezzo del gasolio: {ex}")
            prezzo = None

        testo = self._view._txtPrezzoGasolio
        if prezzo is None:
            testo.value = "Gasolio Piemonte: prezzo non disponibile"
            testo.color = "red"
        elif prezzo["fonte"] == "oggi":
            testo.value = (f"Gasolio Piemonte: {prezzo['prezzo']:.3f} €/l "
                           f"(media di {prezzo['num_prezzi']} distributori, {prezzo['data'].strftime('%d/%m/%Y')})")
            testo.color = "blue"
        elif prezzo["fonte"] == "ultimo":
            testo.value = (f"Gasolio Piemonte: {prezzo['prezzo']:.3f} €/l "
                           f"(ultimo dato del {prezzo['data'].strftime('%d/%m/%Y')}, oggi non disponibile)")
            testo.color = "orange"
        else:
            testo.value = (f"Gasolio Piemonte: {prezzo['prezzo']:.3f} €/l "
                           f"(media dei rifornimenti, prezzo online non disponibile)")
            testo.color = "orange"

    def _testoPrezzoUsato(self):
        prezzo = self._model.getPrezzoGasolio()
        if prezzo is None:
            return ""
        return f" (gasolio a {prezzo['prezzo']:.3f} €/l)"

    def handleAggiornaPrezzoGasolio(self, e):
        self._view._btnAggiornaPrezzo.disabled = True
        self._view.update_page()
        try:
            prezzo = self._model.aggiornaPrezzoGasolio()
        except Exception as ex:
            print(f"Errore nell'aggiornamento del prezzo del gasolio: {ex}")
            prezzo = None
        self.fillPrezzoGasolio()
        self._view._btnAggiornaPrezzo.disabled = False
        self._view.update_page()
        if prezzo is None or prezzo["fonte"] != "oggi":
            self._view.create_alert("Impossibile scaricare il prezzo di oggi: controlla la connessione a internet.")
        else:
            self._view.create_alert("Prezzo del gasolio aggiornato: vale per i prossimi calcoli dei costi.")

    def handleTornaHome(self, e):
        self._giroCalcolato = None
        self._view.load_interface()

    def handleApriGiriSalvati(self, e):
        self._view.load_giri_salvati()

    def handleApriAmministrazione(self, e):
        self._view.load_amministrazione()

    def handleApriGestione(self, e):
        self._view.load_gestione()

    def _disattivaSalvataggio(self):
        self._giroCalcolato = None
        self._view._ddFurgone.options.clear()
        self._view._ddFurgone.value = None
        self._view._ddFurgone.disabled = True
        self._view._btnSalva.disabled = True
        self._view._btnConfronta.disabled = True

    def handleCalcolaGiro(self, e):
        chiaveGiro = self._view._ddGiro.value
        if not chiaveGiro or chiaveGiro not in self._mappaGiri:
            self._view.create_alert("Seleziona un giro dal menu a tendina!")
            return
        autista = self._mappaGiri[chiaveGiro]

        data = self._leggiData(self._view._ddData)
        if data is None:
            return

        partenza = self._view._txtPartenza.value
        arrivo = self._view._txtArrivo.value
        if not partenza or not arrivo or not partenza.strip() or not arrivo.strip():
            self._view.create_alert("Inserisci il punto di partenza e quello di arrivo!")
            return
        partenza = " ".join(partenza.split())
        arrivo = " ".join(arrivo.split())

        testoIndirizzi = self._view._txtIndirizzi.value
        righe = []
        if testoIndirizzi:
            for riga in testoIndirizzi.split("\n"):
                if riga.strip() != "":
                    righe.append(" ".join(riga.split()))
        if len(righe) == 0:
            self._view.create_alert("Inserisci almeno un indirizzo di consegna (uno per riga)!")
            return
        if len(righe) > 80:
            self._view.create_alert("Puoi inserire al massimo 80 indirizzi per giro!")
            return

        senzaComune = []
        for riga in righe:
            if "," not in riga:
                senzaComune.append(riga)
        if len(senzaComune) > 0:
            self._view.create_alert("Scrivi ogni indirizzo con via, numero e comune separati da virgole "
                                    "(es. Via Po, 8, Torino). Righe da correggere: " + "; ".join(senzaComune))
            return

        caricoStr = self._view._txtCarico.value
        carico = None
        if caricoStr and caricoStr.strip() != "":
            try:
                carico = float(caricoStr.replace(",", "."))
            except ValueError:
                self._view.create_alert("Il carico deve essere un numero (kg)!")
                return
            if carico <= 0 or carico > 5000:
                self._view.create_alert("Il carico deve essere compreso tra 1 e 5000 kg!")
                return

        ignoraVincolo = self._view._chkIgnoraVincolo.value
        self._disattivaSalvataggio()
        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(
            ft.Text("Ricerca degli indirizzi in corso (circa 1 secondo per ogni indirizzo nuovo)..."))
        self._view.show_loader(True)
        try:
            giro, nonTrovati = self._model.calcolaGiro(autista, data, partenza, arrivo, righe,
                                                       carico, ignoraVincolo)
            if giro is not None:
                avvisi = self._model.getAvvisi(giro, ignoraVincolo)
        except Exception as ex:
            self._view.txt_result.controls.clear()
            self._view.create_alert(f"Errore durante il calcolo del giro: {ex}")
            return
        finally:
            self._view.show_loader(False)

        self._view.txt_result.controls.clear()
        if giro is None:
            self._view.txt_result.controls.append(
                ft.Text("Indirizzi non trovati: controlla come sono scritti e che il PC sia connesso a internet",
                        color="red", weight="bold"))
            for testo in nonTrovati:
                self._view.txt_result.controls.append(ft.Text(f"  {testo}", color="red"))
            self._view.update_page()
            return

        self._giroCalcolato = giro
        self._mostraGiro(giro, avvisi)

        self._view._ddFurgone.options.clear()
        self._view._ddFurgone.options.append(ft.dropdown.Option(key="0", text="Da assegnare (decido dopo)"))
        for riga in giro.classifica:
            if riga["idoneo"]:
                self._view._ddFurgone.options.append(
                    ft.dropdown.Option(key=str(riga["veicolo"].id_veicolo), text=str(riga["veicolo"])))
        consigliato = giro.getVeicoloConsigliato()
        if consigliato is not None:
            self._view._ddFurgone.value = str(consigliato.id_veicolo)
        else:
            self._view._ddFurgone.value = "0"
        self._view._ddFurgone.disabled = False
        self._view._btnSalva.disabled = False
        self._view._btnConfronta.disabled = False
        self._view.update_page()

    def _mostraGiro(self, giro, avvisi):
        lista = self._view.txt_result.controls
        lista.append(ft.Text(f"Giro {giro.autista.codice_giro} - {giro.autista.getZona()} - "
                             f"{giro.data_giro.strftime('%d/%m/%Y')}", color="green", size=18, weight="bold"))
        lista.append(ft.Text(f"Autista: {giro.autista.nome} {giro.autista.cognome}"))
        if giro.carico_stimato:
            lista.append(ft.Text(f"Carico stimato: {giro.carico_kg:.0f} kg "
                                 f"({len(giro.tappe)} consegne x peso medio)"))
        else:
            lista.append(ft.Text(f"Carico: {giro.carico_kg:.0f} kg"))

        for avviso in avvisi:
            lista.append(ft.Text(f"Attenzione: {avviso}", color="red", weight="bold"))

        consigliato = giro.getVeicoloConsigliato()
        if consigliato is not None:
            for riga in giro.classifica:
                if riga["veicolo"] == consigliato:
                    lista.append(ft.Text(f"Furgone consigliato: {consigliato} - consumo {riga['consumo']:.1f} "
                                         f"l/100km - costo carburante stimato {riga['costo_stimato']:.2f} €"
                                         f"{self._testoPrezzoUsato()}",
                                         color="blue", weight="bold"))

        lista.append(ft.Text(f"Ordine di consegna ({giro.getMetodo()}) - {giro.getKm():.1f} km stimati:",
                             weight="bold"))
        percorso = giro.getPercorsoMigliore()
        for i in range(len(percorso)):
            if i == 0:
                lista.append(ft.Text(f"  Partenza: {percorso[i]}"))
            elif i == len(percorso) - 1:
                lista.append(ft.Text(f"  Arrivo: {percorso[i]}"))
            else:
                lista.append(ft.Text(f"  {i}. {percorso[i]}"))

        lista.append(ft.Text("Confronto algoritmi:", weight="bold"))
        if giro.usaRicorsione():
            riferimento = giro.costo_ottimo
            lista.append(ft.Text(f"  Ricorsione con memoizzazione (ottimo): {giro.costo_ottimo:.1f} km "
                                 f"in {giro.tempo_ottimo * 1000:.1f} ms"))
        else:
            riferimento = giro.costo_2opt
            lista.append(ft.Text(f"  Più di {self._model.maxTappeRicorsione} tappe: l'ottimo esatto richiederebbe "
                                 f"troppo tempo, si usa nearest neighbour migliorato con 2-opt", color="orange"))
        lista.append(ft.Text(f"  Nearest neighbour + 2-opt: {giro.costo_2opt:.1f} km in "
                             f"{(giro.tempo_nn + giro.tempo_2opt) * 1000:.2f} ms"
                             f"{self._testoScarto(giro.costo_2opt, riferimento, giro.usaRicorsione())}"))
        lista.append(ft.Text(f"  Nearest neighbour: {giro.costo_nn:.1f} km in {giro.tempo_nn * 1000:.2f} ms"
                             f"{self._testoScarto(giro.costo_nn, riferimento, giro.usaRicorsione())}"))

        lista.append(ft.Text("Furgoni disponibili:", weight="bold"))
        if len(giro.classifica) == 0:
            lista.append(ft.Text("  Nessun furgone disponibile in questa data.", color="red"))
            return
        tabella = ft.DataTable(columns=[
            ft.DataColumn(ft.Text("Furgone")),
            ft.DataColumn(ft.Text("Portata kg"), numeric=True),
            ft.DataColumn(ft.Text("l/100km"), numeric=True),
            ft.DataColumn(ft.Text("€ carburante"), numeric=True),
            ft.DataColumn(ft.Text("Note")),
        ], rows=[])
        for riga in giro.classifica:
            if riga["idoneo"]:
                nota = "adatto"
                colore = "black"
            else:
                nota = riga["nota"]
                colore = "grey"
            tabella.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text(str(riga["veicolo"]), color=colore)),
                ft.DataCell(ft.Text(str(riga["veicolo"].portata_kg), color=colore)),
                ft.DataCell(ft.Text(f"{riga['consumo']:.1f}", color=colore)),
                ft.DataCell(ft.Text(f"{riga['costo_stimato']:.2f}", color=colore)),
                ft.DataCell(ft.Text(nota, color=colore)),
            ]))
        lista.append(ft.Row([tabella], scroll=ft.ScrollMode.ADAPTIVE))

    def handleSalvaGiro(self, e):
        giro = self._giroCalcolato
        if giro is None:
            self._view.create_alert("Calcola prima il giro!")
            return
        if giro.data_giro < datetime.date.today():
            self._view.create_alert("Non puoi salvare un giro per un giorno già passato!")
            return

        veicolo = None
        chiave = self._view._ddFurgone.value
        if chiave and chiave != "0":
            veicolo = self._model.getVeicoloById(int(chiave))

        messaggio = ""
        if self._model.esisteGiroSalvato(giro.autista, giro.data_giro):
            messaggio += (f"Esiste già un giro {giro.autista.codice_giro} per il "
                          f"{giro.data_giro.strftime('%d/%m/%Y')}: verrà sostituito. ")
        if veicolo is None:
            messaggio += ("Il giro verrà salvato senza furgone: potrai assegnarlo in 'Giri salvati' con "
                          "'Assegna furgoni del giorno'. ")
        if messaggio != "":
            self._view.create_conferma(messaggio + "Continuare?", self._salvaGiro)
        else:
            self._salvaGiro()

    def _salvaGiro(self):
        giro = self._giroCalcolato
        veicolo = None
        chiave = self._view._ddFurgone.value
        if chiave and chiave != "0":
            veicolo = self._model.getVeicoloById(int(chiave))
        if self._model.salvaGiro(giro, veicolo):
            self._view.create_alert("Giro salvato, lo trovi in 'Giri salvati'")
        else:
            self._view.create_alert("Errore nel salvataggio del giro")

    def _formatta(self, valore, moltiplicatore):
        if valore is None:
            return "-"
        return str(round(valore * moltiplicatore, 3))

    def _testoScarto(self, costo, riferimento, esatto):
        if riferimento is None or riferimento <= 0 or costo == riferimento:
            return ""
        scarto = (costo - riferimento) / riferimento * 100
        if esatto:
            return f" (+{scarto:.1f}% rispetto all'ottimo)"
        return f" (+{scarto:.1f}% rispetto al 2-opt)"

    def handleConfronta(self, e):
        if self._giroCalcolato is None:
            self._view.create_alert("Calcola prima il giro!")
            return

        self._view.show_loader(True)
        risultati = self._model.confrontaAlgoritmi()
        self._view.show_loader(False)

        tabella = ft.DataTable(columns=[
            ft.DataColumn(ft.Text("Tappe"), numeric=True),
            ft.DataColumn(ft.Text("Ottimo km"), numeric=True),
            ft.DataColumn(ft.Text("Memo ms"), numeric=True),
            ft.DataColumn(ft.Text("Backtr. ms"), numeric=True),
            ft.DataColumn(ft.Text("NN km"), numeric=True),
            ft.DataColumn(ft.Text("NN ms"), numeric=True),
            ft.DataColumn(ft.Text("2-opt km"), numeric=True),
            ft.DataColumn(ft.Text("2-opt ms"), numeric=True),
            ft.DataColumn(ft.Text("Scarto NN %"), numeric=True),
            ft.DataColumn(ft.Text("Scarto 2-opt %"), numeric=True),
        ], rows=[], column_spacing=20)
        for r in risultati:
            tabella.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text(str(r["n"]))),
                ft.DataCell(ft.Text(self._formatta(r["costo_ottimo"], 1))),
                ft.DataCell(ft.Text(self._formatta(r["tempo_ottimo"], 1000))),
                ft.DataCell(ft.Text(self._formatta(r["tempo_backtracking"], 1000))),
                ft.DataCell(ft.Text(self._formatta(r["costo_nn"], 1))),
                ft.DataCell(ft.Text(self._formatta(r["tempo_nn"], 1000))),
                ft.DataCell(ft.Text(self._formatta(r["costo_2opt"], 1))),
                ft.DataCell(ft.Text(self._formatta(r["tempo_2opt"], 1000))),
                ft.DataCell(ft.Text(self._formatta(r["scarto_nn"], 1))),
                ft.DataCell(ft.Text(self._formatta(r["scarto_2opt"], 1))),
            ]))
        self._view.txt_result.controls.append(
            ft.Text("Confronto al crescere del numero di tappe (prime N tappe del giro):", color="green",
                    weight="bold"))
        self._view.txt_result.controls.append(
            ft.Text(f"Ottimo con memoizzazione fino a {self._model.maxTappeRicorsione} tappe, backtracking fino a "
                    f"{self._model.maxTappeBacktracking}: oltre richiederebbero troppo tempo. Gli scarti sono "
                    f"calcolati rispetto all'ottimo.", size=12))
        self._view.txt_result.controls.append(ft.Row([tabella], scroll=ft.ScrollMode.ADAPTIVE))
        self._view.update_page()

    def fillGiriSalvati(self):
        giri = self._model.getGiriSalvati()
        self._mappaGiriSalvati = {}
        self._giroSalvatoSelezionato = None
        self._view._ddGiroSalvato.options.clear()
        self._view._ddGiroSalvato.value = None
        self._view._btnStampa.disabled = True
        self._view._btnEliminaGiro.disabled = True
        self._view._btnConfermaAssegna.disabled = True
        self._view._txtCaricoSalvato.value = ""
        self._view._txtCaricoSalvato.disabled = True
        self._view._btnAggiornaCarico.disabled = True
        self._view.txt_giri.controls.clear()

        if len(giri) == 0:
            self._view.txt_giri.controls.append(ft.Text("Nessun giro salvato."))
            return

        tabella = ft.DataTable(columns=[
            ft.DataColumn(ft.Text("Data")),
            ft.DataColumn(ft.Text("Giro")),
            ft.DataColumn(ft.Text("Furgone")),
            ft.DataColumn(ft.Text("Tappe"), numeric=True),
            ft.DataColumn(ft.Text("Km"), numeric=True),
        ], rows=[], data_row_max_height=60)
        for g in giri:
            self._mappaGiriSalvati[str(g.id_giro)] = g
            self._view._ddGiroSalvato.options.append(ft.dropdown.Option(key=str(g.id_giro), text=str(g)))
            if g.veicolo is not None:
                furgone = str(g.veicolo)
            else:
                furgone = "non assegnato"
            tabella.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text(g.data_giro.strftime("%d/%m/%Y"))),
                ft.DataCell(ft.Column([ft.Text(g.autista.codice_giro, weight="bold"),
                                       ft.Text(g.autista.getZona(), size=12, color="grey")],
                                      spacing=0, alignment=ft.MainAxisAlignment.CENTER)),
                ft.DataCell(ft.Text(furgone)),
                ft.DataCell(ft.Text(str(len(g.tappe)))),
                ft.DataCell(ft.Text(f"{g.km:.1f}")),
            ]))
        self._view.txt_giri.controls.append(ft.Row([tabella], scroll=ft.ScrollMode.ADAPTIVE))

    def handleSelezionaGiroSalvato(self, e):
        chiave = self._view._ddGiroSalvato.value
        if not chiave or chiave not in self._mappaGiriSalvati:
            return
        giro = self._mappaGiriSalvati[chiave]
        self._giroSalvatoSelezionato = giro

        self._view.txt_giri.controls.clear()
        for riga in giro.getTesto().split("\n"):
            self._view.txt_giri.controls.append(ft.Text(riga))
        self._view.txt_giri.controls.append(self._riquadroMaps(giro))

        costo = self._model.getCostoOperativoGiro(giro)
        self._view.txt_giri.controls.append(self._riquadroCosto(giro, costo))

        self._view._btnStampa.disabled = False
        self._view._btnEliminaGiro.disabled = False
        self._view._txtCaricoSalvato.value = f"{giro.carico_kg:.0f}"
        self._view._txtCaricoSalvato.disabled = False
        self._view._btnAggiornaCarico.disabled = False
        self._view.update_page()

    def _riquadroMaps(self, giro):
        links = giro.getLinksMaps()
        contenuto = [ft.Text("Percorso su Google Maps", weight="bold", color="blue")]
        if len(links) > 1:
            contenuto.append(ft.Text(f"Google Maps accetta al massimo 9 fermate per link: il giro è diviso in "
                                     f"{len(links)} parti consecutive.", size=12, color="grey"))
        for descrizione, url in links:
            contenuto.append(ft.Row([
                ft.Text(descrizione, width=330),
                ft.ElevatedButton("Apri in Maps", icon=ft.icons.MAP, data=url, on_click=self._apriLink),
                ft.ElevatedButton("Copia link", icon=ft.icons.COPY, data=url, on_click=self._copiaLink),
            ]))
        if len(links) > 1:
            contenuto.append(ft.ElevatedButton("Copia tutti i link", icon=ft.icons.COPY_ALL,
                                               on_click=lambda e: self._copiaTuttiILink(giro)))
        return ft.Container(content=ft.Column(contenuto, spacing=6), bgcolor="#e2ecf6",
                            border_radius=8, padding=15)

    def _apriLink(self, e):
        self._view.apri_link(e.control.data)

    def _copiaLink(self, e):
        self._view.copia_testo(e.control.data)
        self._view.create_alert("Link copiato")

    def _copiaTuttiILink(self, giro):
        righe = [f"Giro {giro.autista.codice_giro} del {giro.data_giro.strftime('%d/%m/%Y')}"]
        for descrizione, url in giro.getLinksMaps():
            righe.append(f"{descrizione}\n{url}")
        self._view.copia_testo("\n\n".join(righe))
        self._view.create_alert("Link copiati")

    def handleAggiornaCarico(self, e):
        giro = self._giroSalvatoSelezionato
        if giro is None:
            self._view.create_alert("Seleziona prima un giro salvato!")
            return

        caricoStr = self._view._txtCaricoSalvato.value
        if not caricoStr or caricoStr.strip() == "":
            self._view.create_alert("Inserisci il carico in kg!")
            return
        try:
            carico = float(caricoStr.replace(",", "."))
        except ValueError:
            self._view.create_alert("Il carico deve essere un numero (kg)!")
            return
        if carico <= 0 or carico > 5000:
            self._view.create_alert("Il carico deve essere compreso tra 1 e 5000 kg!")
            return

        esito, furgoneTolto = self._model.aggiornaCarico(giro, carico)
        if not esito:
            self._view.create_alert("Errore nell'aggiornamento del carico")
            return

        chiave = str(giro.id_giro)
        self.fillGiriSalvati()
        if chiave in self._mappaGiriSalvati:
            self._view._ddGiroSalvato.value = chiave
            self.handleSelezionaGiroSalvato(None)
        if furgoneTolto:
            self._view.create_alert(f"Il furgone {giro.veicolo} non porta {carico:.0f} kg, l'ho tolto dal giro")
        else:
            self._view.create_alert("Carico aggiornato")

    def _riquadroCosto(self, giro, costo):
        if giro.veicolo is None:
            contenuto = [ft.Text("Costo operativo", weight="bold", color="blue"),
                         ft.Text("Furgone non assegnato: usa 'Assegna furgoni del giorno' per calcolarlo.",
                                 color="red")]
        elif costo is None:
            contenuto = [ft.Text("Costo operativo", weight="bold", color="blue"),
                         ft.Text("Nessun dato di rifornimenti per questo furgone.", color="red")]
        else:
            contenuto = [
                ft.Text(f"Costo operativo stimato: {costo['totale']:.2f} €", weight="bold", size=18, color="blue"),
                ft.Text(f"Carburante: {costo['carburante']:.2f} € "
                        f"({costo['litri']:.1f} litri x {costo['prezzo_gasolio']:.3f} €/l, "
                        f"consumo medio {costo['consumo']:.1f} l/100km, {costo['carburante_km']:.3f} €/km)"),
                ft.Text(f"Manutenzione, scadenze e guasti: {costo['manutenzione']:.2f} €"),
                ft.Text(f"Calcolato su {giro.km:.1f} km x {costo['costo_km']:.3f} €/km "
                        f"(costo al km del furgone {giro.veicolo.targa})", size=12, color="grey"),
            ]
        return ft.Container(content=ft.Column(contenuto, spacing=4), bgcolor="#e2ecf6",
                            border_radius=8, padding=15)

    def handleStampaGiro(self, e):
        giro = self._giroSalvatoSelezionato
        if giro is None:
            self._view.create_alert("Seleziona prima un giro salvato!")
            return

        percorso = self._creaPdf(giro)
        if percorso is None:
            return

        try:
            os.startfile(percorso, "print")
            self._view.create_alert(f"PDF inviato alla stampante. Copia salvata in {percorso}")
        except Exception:
            try:
                os.startfile(percorso)
                self._view.create_alert("Il PDF è aperto: premi Ctrl+P per stamparlo.")
            except Exception as ex:
                self._view.create_alert(f"Impossibile aprire il PDF ({ex}). Il file è in {percorso}")

    def _creaPdf(self, giro):
        cartella = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stampe")
        nomeFile = f"giro_{giro.autista.codice_giro}_{giro.data_giro.isoformat()}.pdf"
        percorso = os.path.join(cartella, nomeFile)
        try:
            os.makedirs(cartella, exist_ok=True)
            pdf = PdfGiro()
            pdf.creaPdf(giro, percorso)
        except PermissionError:
            self._view.create_alert(f"Il file {nomeFile} è aperto in un altro programma: chiudilo e riprova.")
            return None
        except Exception as ex:
            self._view.create_alert(f"Impossibile creare il PDF: {ex}")
            return None
        return percorso

    def handleAssegnaFurgoni(self, e):
        data = self._leggiData(self._view._ddDataAssegna)
        if data is None:
            return
        ignoraVincoli = self._view._chkIgnoraVincoli.value

        try:
            risultato = self._model.calcolaAssegnazione(data, ignoraVincoli)
        except Exception as ex:
            self._view.create_alert(f"Errore durante l'assegnazione dei furgoni: {ex}")
            return

        self._assegnazioneProposta = None
        self._view._btnConfermaAssegna.disabled = True
        if risultato is None:
            self._view.create_alert(f"Nessun giro salvato per il {data.strftime('%d/%m/%Y')}!")
            self._view.update_page()
            return

        lista = self._view.txt_giri.controls
        lista.clear()
        lista.append(ft.Text(f"Assegnazione ottima dei furgoni per il {data.strftime('%d/%m/%Y')} "
                             f"({len(risultato['righe'])} giri)", color="green", size=18, weight="bold"))

        tabella = ft.DataTable(columns=[
            ft.DataColumn(ft.Text("Giro")),
            ft.DataColumn(ft.Text("Carico kg"), numeric=True),
            ft.DataColumn(ft.Text("Km"), numeric=True),
            ft.DataColumn(ft.Text("Furgone attuale")),
            ft.DataColumn(ft.Text("€ attuale"), numeric=True),
            ft.DataColumn(ft.Text("Furgone proposto")),
            ft.DataColumn(ft.Text("€ proposto"), numeric=True),
        ], rows=[], data_row_max_height=60)

        cambi = 0
        for r in risultato["righe"]:
            g = r["giro"]
            if r["attuale"] is None:
                attuale = "da assegnare"
                costoAttuale = "-"
            else:
                attuale = str(r["attuale"])
                costoAttuale = f"{r['costo_attuale']:.2f}"
                if not r["attuale_valido"]:
                    attuale += " (non più adatto)"
            if r["proposto"] is None:
                proposto = f"nessuno: {r['motivo']}"
                costoProposto = "-"
                colore = "red"
            else:
                proposto = str(r["proposto"])
                costoProposto = f"{r['costo_proposto']:.2f}"
                colore = "black"
                if r["proposto"] != r["attuale"]:
                    colore = "blue"
            if r["proposto"] != r["attuale"]:
                cambi += 1
            tabella.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Column([ft.Text(g.autista.codice_giro, weight="bold"),
                                       ft.Text(g.autista.getZona(), size=12, color="grey")],
                                      spacing=0, alignment=ft.MainAxisAlignment.CENTER)),
                ft.DataCell(ft.Text(f"{g.carico_kg:.0f}")),
                ft.DataCell(ft.Text(f"{g.km:.1f}")),
                ft.DataCell(ft.Text(attuale)),
                ft.DataCell(ft.Text(costoAttuale)),
                ft.DataCell(ft.Text(proposto, color=colore)),
                ft.DataCell(ft.Text(costoProposto, color=colore)),
            ]))
        lista.append(ft.Row([tabella], scroll=ft.ScrollMode.ADAPTIVE))

        lista.append(ft.Text(f"Costo carburante della giornata: attuale {risultato['costo_attuale']:.2f} € - "
                             f"ottimizzato {risultato['costo_nuovo']:.2f} €", weight="bold"))
        if risultato["non_assegnati"] > 0:
            lista.append(ft.Text(f"Attenzione: {risultato['non_assegnati']} giri restano senza furgone.",
                                 color="red", weight="bold"))
        if cambi == 0:
            lista.append(ft.Text("L'assegnazione attuale è già la migliore possibile.", color="green"))
            self._view.update_page()
            return

        risparmio = risultato["costo_attuale"] - risultato["costo_nuovo"]
        if risparmio > 0:
            lista.append(ft.Text(f"Risparmio: {risparmio:.2f} € ({cambi} cambi). "
                                 f"Premi 'Conferma assegnazione' per salvarla.", color="green", weight="bold"))
        else:
            lista.append(ft.Text(f"{cambi} cambi necessari (furgoni non più adatti o giri senza furgone). "
                                 f"Premi 'Conferma assegnazione' per salvarla.", color="blue", weight="bold"))
        self._assegnazioneProposta = risultato
        self._view._btnConfermaAssegna.disabled = False
        self._view.update_page()

    def handleConfermaAssegnazione(self, e):
        if self._assegnazioneProposta is None:
            self._view.create_alert("Calcola prima l'assegnazione dei furgoni!")
            return
        if self._model.salvaAssegnazione(self._assegnazioneProposta):
            self._assegnazioneProposta = None
            self.fillGiriSalvati()
            self._view.create_alert("Assegnazione salvata")
        else:
            self._view.create_alert("Errore nel salvataggio dell'assegnazione")

    def handleEliminaGiroSalvato(self, e):
        if self._giroSalvatoSelezionato is None:
            self._view.create_alert("Seleziona prima un giro salvato!")
            return
        self._view.create_conferma(f"Eliminare il giro {self._giroSalvatoSelezionato}?", self._eliminaGiroSalvato)

    def _eliminaGiroSalvato(self):
        giro = self._giroSalvatoSelezionato
        if giro is None:
            return
        if self._model.eliminaGiroSalvato(giro):
            self.fillGiriSalvati()
            self._view.update_page()
        else:
            self._view.create_alert("Errore nell'eliminazione del giro")

    def fillRiepilogo(self):
        oggi = datetime.date.today()
        veicoli = self._model.getVeicoli()
        autisti = self._model.getAutisti()
        disponibili, nonDisponibili = self._model.getStatoFlotta(oggi)
        autistiDisponibili = self._model.getAutistiDisponibili(oggi)
        scadenze = self._model.getProssimeScadenze(oggi, 30)

        lista = self._view.txt_riepilogo.controls
        lista.clear()
        lista.append(ft.Text(f"Riepilogo al {oggi.strftime('%d/%m/%Y')}", color="green", weight="bold"))
        lista.append(ft.Text(f"Furgoni registrati: {len(veicoli)} (disponibili oggi: {len(disponibili)})"))
        lista.append(ft.Text(f"Giri registrati: {len(autisti)} (autisti presenti oggi: {len(autistiDisponibili)})"))

        if len(nonDisponibili) > 0:
            lista.append(ft.Text("Furgoni fermi oggi:", color="red", weight="bold"))
            for v, motivi in nonDisponibili:
                lista.append(ft.Text(f"  {v} -> {', '.join(motivi)}", color="red"))

        lista.append(ft.Text("Scadenze nei prossimi 30 giorni:", color="orange", weight="bold"))
        if len(scadenze) == 0:
            lista.append(ft.Text("  Nessuna scadenza imminente."))
        for v, tipo, scadenza in scadenze:
            lista.append(ft.Text(f"  {v}: {tipo} il {scadenza.strftime('%d/%m/%Y')}"))

    def handleStatoFlotta(self, e):
        data = self._leggiData(self._view._ddDataStato)
        if data is None:
            return

        disponibili, nonDisponibili = self._model.getStatoFlotta(data)
        autisti = self._model.getAutisti()
        presenti = self._model.getAutistiDisponibili(data)

        lista = self._view.txt_riepilogo.controls
        lista.clear()
        lista.append(ft.Text(f"Stato della flotta il {data.strftime('%d/%m/%Y')}", color="green", weight="bold"))
        lista.append(ft.Text(f"Furgoni disponibili: {len(disponibili)}", weight="bold"))
        for v in disponibili:
            lista.append(ft.Text(f"  {v} - portata {v.portata_kg} kg"))
        lista.append(ft.Text(f"Furgoni non disponibili: {len(nonDisponibili)}", weight="bold"))
        for v, motivi in nonDisponibili:
            lista.append(ft.Text(f"  {v} -> {', '.join(motivi)}", color="red"))
        lista.append(ft.Text("Giri e autisti:", weight="bold"))
        for a in autisti:
            if a in presenti:
                lista.append(ft.Text(f"  {a.codice_giro} ({a.nome} {a.cognome}) - presente"))
            else:
                lista.append(ft.Text(f"  {a.codice_giro} ({a.nome} {a.cognome}) - assente", color="red"))
        self._view.update_page()

    def handleCostiOperativi(self, e):
        costi = self._model.getCostiOperativi()

        lista = self._view.txt_riepilogo.controls
        lista.clear()
        lista.append(ft.Text("Costo operativo dei furgoni (ordinati per costo al km):", color="green", weight="bold"))
        prezzo = self._model.getPrezzoGasolio()
        if prezzo is not None:
            lista.append(ft.Text(f"I costi in € sono quelli già sostenuti; il costo al km stimato usa il consumo medio "
                                 f"del furgone x il prezzo del gasolio ({prezzo['prezzo']:.3f} €/l) più la quota di "
                                 f"scadenze e guasti al km.", size=12, color="grey"))

        tabella = ft.DataTable(columns=[
            ft.DataColumn(ft.Text("Furgone")),
            ft.DataColumn(ft.Text("Km"), numeric=True),
            ft.DataColumn(ft.Text("l/100km"), numeric=True),
            ft.DataColumn(ft.Text("Carburante €"), numeric=True),
            ft.DataColumn(ft.Text("Scadenze €"), numeric=True),
            ft.DataColumn(ft.Text("Guasti €"), numeric=True),
            ft.DataColumn(ft.Text("N. guasti"), numeric=True),
            ft.DataColumn(ft.Text("Totale €"), numeric=True),
            ft.DataColumn(ft.Text("€/km stimato"), numeric=True),
        ], rows=[])
        for riga in costi:
            tabella.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text(str(riga["veicolo"]))),
                ft.DataCell(ft.Text(str(riga["km"]))),
                ft.DataCell(ft.Text(f"{riga['consumo']:.1f}")),
                ft.DataCell(ft.Text(f"{riga['carburante']:.2f}")),
                ft.DataCell(ft.Text(f"{riga['scadenze']:.2f}")),
                ft.DataCell(ft.Text(f"{riga['guasti']:.2f}")),
                ft.DataCell(ft.Text(str(riga["num_guasti"]))),
                ft.DataCell(ft.Text(f"{riga['totale']:.2f}")),
                ft.DataCell(ft.Text(f"{riga['costo_km']:.3f}")),
            ]))
        lista.append(ft.Row([tabella], scroll=ft.ScrollMode.ADAPTIVE))
        self._view.update_page()

    def fillGestioneVeicoli(self):
        veicoli = self._model.getVeicoli()
        self._view._ddVeicolo.options.clear()
        self._view._tabellaVeicoli.rows.clear()
        for v in veicoli:
            self._view._ddVeicolo.options.append(ft.dropdown.Option(key=str(v.id_veicolo), text=str(v)))
            self._view._tabellaVeicoli.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text(v.targa)),
                ft.DataCell(ft.Text(v.modello)),
                ft.DataCell(ft.Text(str(v.portata_kg))),
                ft.DataCell(ft.Text(v.data_immatricolazione.strftime("%d/%m/%Y"))),
            ]))
        self._svuotaFormVeicolo()

    def _svuotaFormVeicolo(self):
        self._veicoloSelezionato = None
        self._view._ddVeicolo.value = None
        self._view._txtTarga.value = ""
        self._view._txtModello.value = ""
        self._view._txtPortata.value = ""
        self._view._txtDataImm.value = ""
        self._view._btnAggiungiVeicolo.disabled = False
        self._view._btnModificaVeicolo.disabled = True
        self._view._btnEliminaVeicolo.disabled = True

    def handleNuovoVeicolo(self, e):
        self._svuotaFormVeicolo()
        self._view.update_page()

    def handleSelezionaVeicolo(self, e):
        chiave = self._view._ddVeicolo.value
        if not chiave:
            return
        veicolo = self._model.getVeicoloById(int(chiave))
        if veicolo is None:
            self._view.create_alert("Veicolo non trovato!")
            return

        self._veicoloSelezionato = veicolo
        self._view._txtTarga.value = veicolo.targa
        self._view._txtModello.value = veicolo.modello
        self._view._txtPortata.value = str(veicolo.portata_kg)
        self._view._txtDataImm.value = veicolo.data_immatricolazione.isoformat()
        self._view._btnAggiungiVeicolo.disabled = True
        self._view._btnModificaVeicolo.disabled = False
        self._view._btnEliminaVeicolo.disabled = False
        self._view.update_page()

    def _leggiFormVeicolo(self, id_escluso):
        targa = self._view._txtTarga.value
        modello = self._view._txtModello.value
        portataStr = self._view._txtPortata.value
        dataStr = self._view._txtDataImm.value

        if not targa or not modello or not portataStr or not dataStr or not modello.strip():
            self._view.create_alert("Compila tutti i campi del veicolo!")
            return None

        targa = targa.replace(" ", "").upper()
        if len(targa) < 5 or len(targa) > 10 or not targa.isalnum():
            self._view.create_alert("La targa deve contenere da 5 a 10 lettere o numeri!")
            return None

        modello = modello.strip()
        if len(modello) > 50:
            self._view.create_alert("Il modello può avere al massimo 50 caratteri!")
            return None

        try:
            portata = int(portataStr)
        except ValueError:
            self._view.create_alert("La portata deve essere un numero intero di kg!")
            return None
        if portata <= 0 or portata > 5000:
            self._view.create_alert("La portata deve essere compresa tra 1 e 5000 kg!")
            return None

        try:
            dataImm = datetime.date.fromisoformat(dataStr.strip())
        except ValueError:
            self._view.create_alert("La data di immatricolazione deve essere nel formato AAAA-MM-GG!")
            return None
        if dataImm > datetime.date.today():
            self._view.create_alert("La data di immatricolazione non può essere nel futuro!")
            return None

        if self._model.esisteTarga(targa, id_escluso):
            self._view.create_alert(f"La targa {targa} c'è già")
            return None

        return targa, modello, portata, dataImm

    def handleAggiungiVeicolo(self, e):
        dati = self._leggiFormVeicolo(0)
        if dati is None:
            return
        targa, modello, portata, dataImm = dati

        if self._model.aggiungiVeicolo(targa, modello, portata, dataImm):
            self.fillGestioneVeicoli()
            self.fillGestioneAutisti()
            self._view.create_alert(f"Veicolo {targa} aggiunto")
        else:
            self._view.create_alert("Errore nell'inserimento del veicolo")

    def handleModificaVeicolo(self, e):
        if self._veicoloSelezionato is None:
            self._view.create_alert("Seleziona prima un veicolo!")
            return
        dati = self._leggiFormVeicolo(self._veicoloSelezionato.id_veicolo)
        if dati is None:
            return
        targa, modello, portata, dataImm = dati

        if self._model.modificaVeicolo(self._veicoloSelezionato, targa, modello, portata, dataImm):
            self.fillGestioneVeicoli()
            self.fillGestioneAutisti()
            self._view.update_page()
        else:
            self._view.create_alert("Errore nella modifica del veicolo")

    def handleEliminaVeicolo(self, e):
        if self._veicoloSelezionato is None:
            self._view.create_alert("Seleziona prima un veicolo!")
            return
        self._view.create_conferma(f"Eliminare {self._veicoloSelezionato}? Verranno cancellati anche "
                                   f"rifornimenti, guasti e scadenze del mezzo.", self._eliminaVeicolo)

    def _eliminaVeicolo(self):
        veicolo = self._veicoloSelezionato
        if veicolo is None:
            return
        if self._model.eliminaVeicolo(veicolo):
            self.fillGestioneVeicoli()
            self.fillGestioneAutisti()
            self._view.update_page()
        else:
            self._view.create_alert("Errore nell'eliminazione del veicolo")

    def fillGestioneAutisti(self):
        autisti = self._model.getAutisti()
        veicoli = self._model.getVeicoli()

        self._view._ddVincolo.options.clear()
        self._view._ddVincolo.options.append(ft.dropdown.Option(key="0", text="Nessun vincolo"))
        for v in veicoli:
            self._view._ddVincolo.options.append(ft.dropdown.Option(key=str(v.id_veicolo), text=str(v)))

        self._view._ddAutista.options.clear()
        self._view._tabellaAutisti.rows.clear()
        for a in autisti:
            self._view._ddAutista.options.append(ft.dropdown.Option(key=str(a.id_autista), text=a.codice_giro))
            vincolo = "nessuno"
            if a.id_veicolo_vincolato is not None:
                veicolo = self._model.getVeicoloById(a.id_veicolo_vincolato)
                if a.vincolo_attivo:
                    vincolo = f"{veicolo} (attivo)"
                else:
                    vincolo = f"{veicolo} (disattivato)"
            self._view._tabellaAutisti.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Column([ft.Text(a.codice_giro, weight="bold"),
                                       ft.Text(a.getZona(), size=12, color="grey")],
                                      spacing=0, alignment=ft.MainAxisAlignment.CENTER)),
                ft.DataCell(ft.Text(f"{a.nome} {a.cognome}")),
                ft.DataCell(ft.Text(vincolo)),
            ]))
        self._svuotaFormAutista()

    def _svuotaFormAutista(self):
        self._autistaSelezionato = None
        self._view._ddAutista.value = None
        self._view._txtCodiceGiro.value = ""
        self._view._txtNome.value = ""
        self._view._txtCognome.value = ""
        self._view._txtZona.value = ""
        self._view._ddVincolo.value = "0"
        self._view._chkVincoloAttivo.value = False
        self._view._btnAggiungiAutista.disabled = False
        self._view._btnModificaAutista.disabled = True
        self._view._btnEliminaAutista.disabled = True

    def handleNuovoAutista(self, e):
        self._svuotaFormAutista()
        self._view.update_page()

    def handleSelezionaAutista(self, e):
        chiave = self._view._ddAutista.value
        if not chiave:
            return
        autista = self._model.getAutistaById(int(chiave))
        if autista is None:
            self._view.create_alert("Giro non trovato!")
            return

        self._autistaSelezionato = autista
        self._view._txtCodiceGiro.value = autista.codice_giro
        self._view._txtNome.value = autista.nome
        self._view._txtCognome.value = autista.cognome
        if autista.zona is None:
            self._view._txtZona.value = ""
        else:
            self._view._txtZona.value = autista.zona
        if autista.id_veicolo_vincolato is None:
            self._view._ddVincolo.value = "0"
        else:
            self._view._ddVincolo.value = str(autista.id_veicolo_vincolato)
        self._view._chkVincoloAttivo.value = autista.vincolo_attivo
        self._view._btnAggiungiAutista.disabled = True
        self._view._btnModificaAutista.disabled = False
        self._view._btnEliminaAutista.disabled = False
        self._view.update_page()

    def _leggiFormAutista(self, id_escluso):
        codice = self._view._txtCodiceGiro.value
        nome = self._view._txtNome.value
        cognome = self._view._txtCognome.value
        zona = self._view._txtZona.value
        chiaveVincolo = self._view._ddVincolo.value
        vincoloAttivo = self._view._chkVincoloAttivo.value

        if not codice or not codice.strip():
            self._view.create_alert("Inserisci il nome del giro (es. PAORIN)!")
            return None
        codice = codice.strip().upper()
        if len(codice) < 3 or len(codice) > 10 or not codice.isalnum():
            self._view.create_alert("Il nome del giro deve avere da 3 a 10 lettere o numeri!")
            return None

        if not nome or not cognome or not nome.strip() or not cognome.strip():
            self._view.create_alert("Inserisci nome e cognome dell'autista!")
            return None
        nome = nome.strip().title()
        cognome = cognome.strip().title()
        if len(nome) > 50 or len(cognome) > 50:
            self._view.create_alert("Nome e cognome possono avere al massimo 50 caratteri!")
            return None
        for carattere in nome + cognome:
            if not (carattere.isalpha() or carattere in " '-"):
                self._view.create_alert("Nome e cognome possono contenere solo lettere, spazi e apostrofi!")
                return None

        if zona is None or zona.strip() == "":
            zona = None
        else:
            zona = zona.strip()
            if len(zona) > 100:
                self._view.create_alert("La zona può avere al massimo 100 caratteri!")
                return None

        idVincolo = None
        if chiaveVincolo and chiaveVincolo != "0":
            idVincolo = int(chiaveVincolo)
        if vincoloAttivo and idVincolo is None:
            self._view.create_alert("Per attivare il vincolo scegli il furgone vincolato!")
            return None

        if self._model.esisteCodiceGiro(codice, id_escluso):
            self._view.create_alert(f"Il giro {codice} c'è già")
            return None

        return codice, nome, cognome, zona, idVincolo, vincoloAttivo

    def handleAggiungiAutista(self, e):
        dati = self._leggiFormAutista(0)
        if dati is None:
            return
        codice, nome, cognome, zona, idVincolo, vincoloAttivo = dati

        if self._model.aggiungiAutista(codice, nome, cognome, zona, idVincolo, vincoloAttivo):
            self.fillGestioneAutisti()
            self._view.create_alert(f"Giro {codice} aggiunto")
        else:
            self._view.create_alert("Errore nell'inserimento del giro")

    def handleModificaAutista(self, e):
        if self._autistaSelezionato is None:
            self._view.create_alert("Seleziona prima un giro!")
            return
        dati = self._leggiFormAutista(self._autistaSelezionato.id_autista)
        if dati is None:
            return
        codice, nome, cognome, zona, idVincolo, vincoloAttivo = dati

        if self._model.modificaAutista(self._autistaSelezionato, codice, nome, cognome, zona,
                                       idVincolo, vincoloAttivo):
            self.fillGestioneAutisti()
            self._view.update_page()
        else:
            self._view.create_alert("Errore nella modifica del giro")

    def handleEliminaAutista(self, e):
        if self._autistaSelezionato is None:
            self._view.create_alert("Seleziona prima un giro!")
            return
        self._view.create_conferma(f"Eliminare il giro {self._autistaSelezionato.codice_giro}? Verranno "
                                   f"cancellati anche i giri salvati e le assenze dell'autista.",
                                   self._eliminaAutista)

    def _eliminaAutista(self):
        autista = self._autistaSelezionato
        if autista is None:
            return
        if self._model.eliminaAutista(autista):
            self.fillGestioneAutisti()
            self._view.update_page()
        else:
            self._view.create_alert("Errore nell'eliminazione del giro")
