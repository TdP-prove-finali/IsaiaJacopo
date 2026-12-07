import flet as ft


class View:
    def __init__(self, page: ft.Page):
        self._page = page
        self._page.title = "Venco Trasporti - Pianificazione giri"
        self._page.horizontal_alignment = 'CENTER'
        self._page.theme_mode = ft.ThemeMode.LIGHT
        self._page.bgcolor = "#ebf4f4"
        self._page.window_height = 850
        self._page.window_width = 1150
        self._controller = None
        self._title = None
        self.txt_result = None

    def _aggiungiPrezzoGasolio(self):
        self._txtPrezzoGasolio = ft.Text("", size=13, weight="bold")
        self._btnAggiornaPrezzo = ft.IconButton(icon=ft.icons.REFRESH, icon_size=18,
                                                tooltip="Aggiorna prezzo gasolio",
                                                on_click=self._controller.handleAggiornaPrezzoGasolio)
        rowPrezzo = ft.Row([self._txtPrezzoGasolio,
                            self._btnAggiornaPrezzo], alignment=ft.MainAxisAlignment.END)
        self._page.controls.append(rowPrezzo)
        self._controller.fillPrezzoGasolio()

    def load_interface(self):
        self._page.controls.clear()
        self._aggiungiPrezzoGasolio()

        self._title = ft.Text("Venco Trasporti - Pianificazione giri", color="blue", size=24)
        self._btnGiriSalvati = ft.ElevatedButton("Giri salvati", icon=ft.icons.LIST_ALT,
                                                 on_click=self._controller.handleApriGiriSalvati)
        self._btnAmministrazione = ft.ElevatedButton("Amministrazione", icon=ft.icons.SETTINGS,
                                                     on_click=self._controller.handleApriAmministrazione)
        row0 = ft.Row([self._title, self._btnGiriSalvati, self._btnAmministrazione],
                      alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(row0)

        self._ddGiro = ft.Dropdown(label="Giro", width=250, on_change=self._controller.handleSelezionaGiro)
        self._txtZonaGiro = ft.Text("", size=12, color="grey", width=250)
        self._ddData = ft.Dropdown(label="Data del giro", width=200)
        self._txtCarico = ft.TextField(label="Carico totale kg (facoltativo)", width=250)
        row1 = ft.Row([ft.Column([self._ddGiro, self._txtZonaGiro], spacing=2), self._ddData, self._txtCarico],
                      alignment=ft.MainAxisAlignment.CENTER, vertical_alignment=ft.CrossAxisAlignment.START)
        self._page.controls.append(row1)

        self._txtPartenza = ft.TextField(label="Partenza", value="Settimo Torinese", width=250)
        self._txtArrivo = ft.TextField(label="Arrivo", value="Ivrea", width=250)
        self._chkIgnoraVincolo = ft.Checkbox(label="Ignora vincolo furgone", value=False)
        row2 = ft.Row([self._txtPartenza, self._txtArrivo, self._chkIgnoraVincolo],
                      alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(row2)

        self._txtIndirizzi = ft.TextField(label="Indirizzi delle consegne (uno per riga, es. Via Po, 8, Torino)",
                                          multiline=True,
                                          min_lines=5, max_lines=8, width=980)
        self._page.controls.append(ft.Row([self._txtIndirizzi], alignment=ft.MainAxisAlignment.CENTER))

        self._btnCalcola = ft.ElevatedButton("Calcola giro",
                                             on_click=self._controller.handleCalcolaGiro)
        self._ddFurgone = ft.Dropdown(label="Furgone da usare", width=300, disabled=True)
        self._btnSalva = ft.ElevatedButton("Salva giro", icon=ft.icons.SAVE,
                                           on_click=self._controller.handleSalvaGiro, disabled=True)
        self._btnConfronta = ft.ElevatedButton("Confronta algoritmi", on_click=self._controller.handleConfronta,
                                               disabled=True)
        row4 = ft.Row([self._btnCalcola, self._ddFurgone, self._btnSalva, self._btnConfronta],
                      alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(row4)

        self._progressBar = ft.ProgressBar(visible=False, color="blue", width=980)
        self._page.controls.append(self._progressBar)

        self._controller.fillDDGiro()
        self._controller.fillDDData(self._ddData)

        self.txt_result = ft.ListView(expand=1, spacing=8, padding=20, auto_scroll=False)
        self._page.controls.append(self.txt_result)
        self._page.update()

    def load_giri_salvati(self):
        self._page.controls.clear()
        self._aggiungiPrezzoGasolio()

        self._title = ft.Text("Giri salvati", color="blue", size=24)
        self._page.controls.append(self._title)

        self._ddGiroSalvato = ft.Dropdown(label="Seleziona un giro salvato", width=380,
                                          on_change=self._controller.handleSelezionaGiroSalvato)
        self._btnStampa = ft.ElevatedButton("Stampa PDF", icon=ft.icons.PRINT,
                                            on_click=self._controller.handleStampaGiro, disabled=True)
        self._btnEliminaGiro = ft.ElevatedButton("Elimina", color="red",
                                                 on_click=self._controller.handleEliminaGiroSalvato, disabled=True)
        self._btnTornaHome = ft.ElevatedButton("Torna alla home", icon=ft.icons.ARROW_BACK,
                                               on_click=self._controller.handleTornaHome)
        row1 = ft.Row([self._ddGiroSalvato, self._btnStampa, self._btnEliminaGiro,
                       self._btnTornaHome], alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(row1)

        self._txtCaricoSalvato = ft.TextField(label="Carico (kg)", width=150, disabled=True)
        self._btnAggiornaCarico = ft.ElevatedButton("Aggiorna carico", icon=ft.icons.SCALE,
                                                    on_click=self._controller.handleAggiornaCarico, disabled=True)
        rowCarico = ft.Row([self._txtCaricoSalvato, self._btnAggiornaCarico], alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(rowCarico)

        self._ddDataAssegna = ft.Dropdown(label="Giorno da ottimizzare", width=200)
        self._chkIgnoraVincoli = ft.Checkbox(label="Ignora vincoli furgone", value=False)
        self._btnAssegna = ft.ElevatedButton("Assegna furgoni del giorno", icon=ft.icons.AUTO_FIX_HIGH,
                                             on_click=self._controller.handleAssegnaFurgoni)
        self._btnConfermaAssegna = ft.ElevatedButton("Conferma assegnazione", icon=ft.icons.CHECK,
                                                     on_click=self._controller.handleConfermaAssegnazione,
                                                     disabled=True)
        row2 = ft.Row([self._ddDataAssegna, self._chkIgnoraVincoli, self._btnAssegna, self._btnConfermaAssegna],
                      alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(row2)

        self.txt_giri = ft.ListView(expand=1, spacing=8, padding=20, auto_scroll=False)
        self._page.controls.append(self.txt_giri)

        self._controller.fillDDData(self._ddDataAssegna)
        self._controller.fillGiriSalvati()
        self._page.update()

    def load_amministrazione(self):
        self._page.controls.clear()
        self._aggiungiPrezzoGasolio()

        self._title = ft.Text("Amministrazione", color="blue", size=24)
        self._page.controls.append(self._title)

        self._btnGestione = ft.ElevatedButton("Gestione veicoli e giri", icon=ft.icons.LOCAL_SHIPPING,
                                              on_click=self._controller.handleApriGestione)
        self._btnCostiOperativi = ft.ElevatedButton("Costi operativi", icon=ft.icons.EURO,
                                                    on_click=self._controller.handleCostiOperativi)
        self._btnTornaHome = ft.ElevatedButton("Torna alla home", icon=ft.icons.ARROW_BACK,
                                               on_click=self._controller.handleTornaHome)
        row1 = ft.Row([self._btnGestione, self._btnCostiOperativi, self._btnTornaHome],
                      alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(row1)

        self._ddDataStato = ft.Dropdown(label="Data", width=200)
        self._btnStatoFlotta = ft.ElevatedButton("Stato flotta", on_click=self._controller.handleStatoFlotta)
        row2 = ft.Row([self._ddDataStato, self._btnStatoFlotta], alignment=ft.MainAxisAlignment.CENTER)
        self._page.controls.append(row2)

        self.txt_riepilogo = ft.ListView(expand=1, spacing=8, padding=20, auto_scroll=False)
        self._page.controls.append(self.txt_riepilogo)

        self._controller.fillDDData(self._ddDataStato)
        self._controller.fillRiepilogo()
        self._page.update()

    def load_gestione(self):
        self._page.controls.clear()
        self._aggiungiPrezzoGasolio()

        self._title = ft.Text("Amministrazione - Gestione veicoli e giri", color="blue", size=24)
        self._page.controls.append(self._title)

        self._ddVeicolo = ft.Dropdown(label="Seleziona veicolo da modificare", width=350,
                                      on_change=self._controller.handleSelezionaVeicolo)
        self._btnNuovoVeicolo = ft.ElevatedButton("Nuovo veicolo", icon=ft.icons.ADD,
                                                  on_click=self._controller.handleNuovoVeicolo)
        rowV1 = ft.Row([self._ddVeicolo, self._btnNuovoVeicolo], alignment=ft.MainAxisAlignment.CENTER)

        self._txtTarga = ft.TextField(label="Targa", width=150)
        self._txtModello = ft.TextField(label="Modello", width=200)
        self._txtPortata = ft.TextField(label="Portata (kg)", width=150)
        self._txtDataImm = ft.TextField(label="Immatricolazione (AAAA-MM-GG)", width=250)
        rowV2 = ft.Row([self._txtTarga, self._txtModello, self._txtPortata, self._txtDataImm],
                       alignment=ft.MainAxisAlignment.CENTER)

        self._btnAggiungiVeicolo = ft.ElevatedButton("Aggiungi", on_click=self._controller.handleAggiungiVeicolo)
        self._btnModificaVeicolo = ft.ElevatedButton("Salva modifiche", on_click=self._controller.handleModificaVeicolo,
                                                     disabled=True)
        self._btnEliminaVeicolo = ft.ElevatedButton("Elimina", color="red", on_click=self._controller.handleEliminaVeicolo,
                                                    disabled=True)
        rowV3 = ft.Row([self._btnAggiungiVeicolo, self._btnModificaVeicolo, self._btnEliminaVeicolo],
                       alignment=ft.MainAxisAlignment.CENTER)

        self._tabellaVeicoli = ft.DataTable(columns=[
            ft.DataColumn(ft.Text("Targa")),
            ft.DataColumn(ft.Text("Modello")),
            ft.DataColumn(ft.Text("Portata (kg)"), numeric=True),
            ft.DataColumn(ft.Text("Immatricolazione")),
        ], rows=[])

        schedaVeicoli = ft.Column([rowV1, rowV2, rowV3,
                                   ft.Row([self._tabellaVeicoli], alignment=ft.MainAxisAlignment.CENTER)],
                                  scroll=ft.ScrollMode.ADAPTIVE, spacing=15)

        self._ddAutista = ft.Dropdown(label="Seleziona giro da modificare", width=350,
                                      on_change=self._controller.handleSelezionaAutista)
        self._btnNuovoAutista = ft.ElevatedButton("Nuovo giro", icon=ft.icons.ADD,
                                                  on_click=self._controller.handleNuovoAutista)
        rowA1 = ft.Row([self._ddAutista, self._btnNuovoAutista], alignment=ft.MainAxisAlignment.CENTER)

        self._txtCodiceGiro = ft.TextField(label="Nome giro (es. PAORIN)", width=200)
        self._txtNome = ft.TextField(label="Nome autista", width=200)
        self._txtCognome = ft.TextField(label="Cognome autista", width=200)
        rowA2 = ft.Row([self._txtCodiceGiro, self._txtNome, self._txtCognome], alignment=ft.MainAxisAlignment.CENTER)

        self._txtZona = ft.TextField(label="Zona (vuoto = jolly)", width=400)
        self._ddVincolo = ft.Dropdown(label="Furgone vincolato", width=300)
        self._chkVincoloAttivo = ft.Checkbox(label="Vincolo attivo", value=False)
        rowA3 = ft.Row([self._txtZona, self._ddVincolo, self._chkVincoloAttivo], alignment=ft.MainAxisAlignment.CENTER)

        self._btnAggiungiAutista = ft.ElevatedButton("Aggiungi", on_click=self._controller.handleAggiungiAutista)
        self._btnModificaAutista = ft.ElevatedButton("Salva modifiche", on_click=self._controller.handleModificaAutista,
                                                     disabled=True)
        self._btnEliminaAutista = ft.ElevatedButton("Elimina", color="red", on_click=self._controller.handleEliminaAutista,
                                                    disabled=True)
        rowA4 = ft.Row([self._btnAggiungiAutista, self._btnModificaAutista, self._btnEliminaAutista],
                       alignment=ft.MainAxisAlignment.CENTER)

        self._tabellaAutisti = ft.DataTable(columns=[
            ft.DataColumn(ft.Text("Giro")),
            ft.DataColumn(ft.Text("Autista")),
            ft.DataColumn(ft.Text("Furgone vincolato")),
        ], rows=[], data_row_max_height=60)

        schedaAutisti = ft.Column([rowA1, rowA2, rowA3, rowA4,
                                   ft.Row([self._tabellaAutisti], alignment=ft.MainAxisAlignment.CENTER)],
                                  scroll=ft.ScrollMode.ADAPTIVE, spacing=15)

        self._tabs = ft.Tabs(selected_index=0, expand=1, tabs=[
            ft.Tab(text="Veicoli", icon=ft.icons.LOCAL_SHIPPING, content=ft.Container(schedaVeicoli, padding=20)),
            ft.Tab(text="Giri e autisti", icon=ft.icons.PERSON, content=ft.Container(schedaAutisti, padding=20)),
        ])
        self._page.controls.append(self._tabs)

        self._btnTornaAmministrazione = ft.ElevatedButton("Torna all'amministrazione", icon=ft.icons.ARROW_BACK,
                                                          on_click=self._controller.handleApriAmministrazione)
        self._page.controls.append(ft.Row([self._btnTornaAmministrazione], alignment=ft.MainAxisAlignment.CENTER))

        self._controller.fillGestioneVeicoli()
        self._controller.fillGestioneAutisti()
        self._page.update()

    @property
    def controller(self):
        return self._controller

    @controller.setter
    def controller(self, controller):
        self._controller = controller

    def set_controller(self, controller):
        self._controller = controller

    def create_alert(self, message):
        dlg = ft.AlertDialog(title=ft.Text(message))
        self._page.dialog = dlg
        dlg.open = True
        self._page.update()

    def create_conferma(self, message, funzioneSi):
        def chiudi(e):
            dlg.open = False
            self._page.update()

        def conferma(e):
            dlg.open = False
            self._page.update()
            funzioneSi()

        dlg = ft.AlertDialog(modal=True, title=ft.Text(message),
                             actions=[ft.TextButton("Sì", on_click=conferma),
                                      ft.TextButton("No", on_click=chiudi)],
                             actions_alignment=ft.MainAxisAlignment.END)
        self._page.dialog = dlg
        dlg.open = True
        self._page.update()

    def show_loader(self, mostra):
        self._progressBar.visible = mostra
        self._page.update()

    def apri_link(self, url):
        self._page.launch_url(url)

    def copia_testo(self, testo):
        self._page.set_clipboard(testo)

    def update_page(self):
        self._page.update()
