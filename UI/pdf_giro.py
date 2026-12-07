from fpdf import FPDF


class PdfGiro(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)

    def testo(self, stringa):
        return stringa.encode("latin-1", "replace").decode("latin-1")

    def creaPdf(self, giro, percorsoFile):
        self.add_page()

        self.set_font("Helvetica", "B", 18)
        self.cell(0, 10, self.testo(f"Giro {giro.autista.codice_giro} del {giro.data_giro.strftime('%d/%m/%Y')}"),
                  new_x="LMARGIN", new_y="NEXT")

        self.set_font("Helvetica", "", 11)
        self.cell(0, 6, self.testo(f"Autista: {giro.autista.nome} {giro.autista.cognome} - Zona: {giro.autista.getZona()}"),
                  new_x="LMARGIN", new_y="NEXT")
        if giro.veicolo is not None:
            furgone = f"{giro.veicolo.modello} {giro.veicolo.targa}"
        else:
            furgone = "da decidere"
        self.cell(0, 6, self.testo(f"Furgone: {furgone}"), new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 6, f"Fermate: {len(giro.tappe)} - Km: {giro.km:.0f} - Carico: {giro.carico_kg:.0f} kg",
                  new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

        self.set_font("Helvetica", "B", 11)
        self.cell(0, 7, self.testo(f"Partenza: {giro.partenza}"), new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 11)
        for i in range(len(giro.tappe)):
            self.cell(10, 7, f"{i + 1}.", border=1, align="C")
            self.cell(0, 7, self.testo(giro.tappe[i]), border=1, new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 7, self.testo(f"Arrivo: {giro.arrivo}"), new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

        self.set_font("Helvetica", "", 11)
        self.set_text_color(0, 0, 255)
        for descrizione, url in giro.getLinksMaps():
            self.cell(0, 7, self.testo(f"Google Maps - {descrizione}"), link=url, new_x="LMARGIN", new_y="NEXT")

        self.output(percorsoFile)
