from database.DB_connect import DBConnect
from model.veicolo import Veicolo
from model.autista import Autista
from model.punto_consegna import PuntoConsegna
from model.giro_salvato import GiroSalvato


class DAO():
    def __init__(self):
        pass

    @staticmethod
    def creaAutista(row):
        return Autista(row["id_autista"], row["codice_giro"], row["nome"], row["cognome"], row["zona"],
                       row["id_veicolo_vincolato"], row["vincolo_attivo"] == 1)

    @staticmethod
    def getAllVeicoli():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM veicoli ORDER BY id_veicolo"
        risultati = []
        try:
            cursor.execute(query)
            for row in cursor:
                risultati.append(Veicolo(row["id_veicolo"], row["targa"], row["modello"],
                                         row["portata_kg"], row["data_immatricolazione"]))
            return risultati
        except Exception as e:
            print(f"Errore in getAllVeicoli: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getVeicoliGuasti(data):
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT g.id_veicolo, g.descrizione
                   FROM guasti g
                   WHERE g.data_inizio <= %s
                   AND (g.data_fine IS NULL OR g.data_fine >= %s)"""
        risultati = []
        try:
            cursor.execute(query, (data, data))
            for row in cursor:
                risultati.append((row["id_veicolo"], row["descrizione"]))
            return risultati
        except Exception as e:
            print(f"Errore in getVeicoliGuasti: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getScadenzeSuperate(data):
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT s.id_veicolo, s.tipo, MAX(s.data_scadenza) AS ultima_scadenza
                   FROM scadenze s
                   GROUP BY s.id_veicolo, s.tipo
                   HAVING MAX(s.data_scadenza) < %s"""
        risultati = []
        try:
            cursor.execute(query, (data,))
            for row in cursor:
                risultati.append((row["id_veicolo"], row["tipo"], row["ultima_scadenza"]))
            return risultati
        except Exception as e:
            print(f"Errore in getScadenzeSuperate: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getProssimeScadenze(data, giorni):
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT s.id_veicolo, s.tipo, MAX(s.data_scadenza) AS ultima_scadenza
                   FROM scadenze s
                   GROUP BY s.id_veicolo, s.tipo
                   HAVING MAX(s.data_scadenza) >= %s
                   AND MAX(s.data_scadenza) <= DATE_ADD(%s, INTERVAL %s DAY)"""
        risultati = []
        try:
            cursor.execute(query, (data, data, giorni))
            for row in cursor:
                risultati.append((row["id_veicolo"], row["tipo"], row["ultima_scadenza"]))
            return risultati
        except Exception as e:
            print(f"Errore in getProssimeScadenze: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getAllAutisti():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM autisti ORDER BY codice_giro"
        risultati = []
        try:
            cursor.execute(query)
            for row in cursor:
                risultati.append(DAO.creaAutista(row))
            return risultati
        except Exception as e:
            print(f"Errore in getAllAutisti: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getAutistiDisponibili(data):
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT a.*
                   FROM autisti a
                   WHERE a.id_autista NOT IN (SELECT s.id_autista
                                              FROM assenze s
                                              WHERE %s BETWEEN s.data_inizio AND s.data_fine)
                   ORDER BY a.codice_giro"""
        risultati = []
        try:
            cursor.execute(query, (data,))
            for row in cursor:
                risultati.append(DAO.creaAutista(row))
            return risultati
        except Exception as e:
            print(f"Errore in getAutistiDisponibili: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getDatiCarburante():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT r.id_veicolo, SUM(r.litri) AS litri, SUM(r.costo) AS costo,
                          MAX(r.km_contachilometri) - MIN(r.km_contachilometri) AS km
                   FROM rifornimenti r
                   GROUP BY r.id_veicolo"""
        risultati = []
        try:
            cursor.execute(query)
            for row in cursor:
                risultati.append((row["id_veicolo"], float(row["litri"]), float(row["costo"]), int(row["km"])))
            return risultati
        except Exception as e:
            print(f"Errore in getDatiCarburante: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getCostiGuasti():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT g.id_veicolo, COUNT(*) AS num_guasti, SUM(g.costo_riparazione) AS costo
                   FROM guasti g
                   GROUP BY g.id_veicolo"""
        risultati = []
        try:
            cursor.execute(query)
            for row in cursor:
                risultati.append((row["id_veicolo"], row["num_guasti"], float(row["costo"])))
            return risultati
        except Exception as e:
            print(f"Errore in getCostiGuasti: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getCostiScadenze():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT s.id_veicolo, SUM(s.costo) AS costo
                   FROM scadenze s
                   WHERE s.data_scadenza <= CURDATE()
                   GROUP BY s.id_veicolo"""
        risultati = []
        try:
            cursor.execute(query)
            for row in cursor:
                risultati.append((row["id_veicolo"], float(row["costo"])))
            return risultati
        except Exception as e:
            print(f"Errore in getCostiScadenze: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getPesoMedioConsegna():
        conn = DBConnect.get_connection()
        if conn is None:
            return 0
        cursor = conn.cursor(dictionary=True)
        query = "SELECT AVG(peso_kg) AS media FROM consegne"
        try:
            cursor.execute(query)
            row = cursor.fetchone()
            if row is None or row["media"] is None:
                return 0
            return float(row["media"])
        except Exception as e:
            print(f"Errore in getPesoMedioConsegna: {e}")
            return 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getAllPunti():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM punti_consegna ORDER BY id_punto"
        risultati = []
        try:
            cursor.execute(query)
            for row in cursor:
                risultati.append(PuntoConsegna(row["id_punto"], row["codice"], row["comune"], row["zona"],
                                               float(row["latitudine"]), float(row["longitudine"]),
                                               row["deposito"] == 1))
            return risultati
        except Exception as e:
            print(f"Errore in getAllPunti: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getAllStrade():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM strade"
        risultati = []
        try:
            cursor.execute(query)
            for row in cursor:
                risultati.append((row["id_punto_a"], row["id_punto_b"], float(row["distanza_km"])))
            return risultati
        except Exception as e:
            print(f"Errore in getAllStrade: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getCoordinateIndirizzo(testo):
        conn = DBConnect.get_connection()
        if conn is None:
            return None
        cursor = conn.cursor(dictionary=True)
        query = "SELECT latitudine, longitudine FROM indirizzi WHERE testo = %s"
        try:
            cursor.execute(query, (testo,))
            row = cursor.fetchone()
            if row is None:
                return None
            return float(row["latitudine"]), float(row["longitudine"])
        except Exception as e:
            print(f"Errore in getCoordinateIndirizzo: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def insertIndirizzo(testo, latitudine, longitudine):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """INSERT INTO indirizzi (testo, latitudine, longitudine)
                   VALUES (%s, %s, %s)"""
        try:
            cursor.execute(query, (testo, round(latitudine, 6), round(longitudine, 6)))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in insertIndirizzo: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getVeicoliOccupati(data, id_autista_escluso):
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT g.id_veicolo, a.codice_giro
                   FROM giri_salvati g
                   JOIN autisti a ON g.id_autista = a.id_autista
                   WHERE g.data_giro = %s AND g.id_veicolo IS NOT NULL AND g.id_autista <> %s"""
        risultati = []
        try:
            cursor.execute(query, (data, id_autista_escluso))
            for row in cursor:
                risultati.append((row["id_veicolo"], row["codice_giro"]))
            return risultati
        except Exception as e:
            print(f"Errore in getVeicoliOccupati: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getIdGiroSalvato(id_autista, data):
        conn = DBConnect.get_connection()
        if conn is None:
            return None
        cursor = conn.cursor(dictionary=True)
        query = "SELECT id_giro FROM giri_salvati WHERE id_autista = %s AND data_giro = %s"
        try:
            cursor.execute(query, (id_autista, data))
            row = cursor.fetchone()
            if row is None:
                return None
            return row["id_giro"]
        except Exception as e:
            print(f"Errore in getIdGiroSalvato: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def insertGiroSalvato(id_autista, data, partenza, arrivo, id_veicolo, carico, km, costo, metodo, tappe):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("""SELECT id_giro FROM giri_salvati
                              WHERE id_autista = %s AND data_giro = %s""", (id_autista, data))
            vecchi = cursor.fetchall()
            for row in vecchi:
                cursor.execute("DELETE FROM tappe_giro WHERE id_giro = %s", (row[0],))
                cursor.execute("DELETE FROM giri_salvati WHERE id_giro = %s", (row[0],))

            cursor.execute("""INSERT INTO giri_salvati (id_autista, data_giro, partenza, arrivo, id_veicolo,
                                                        carico_kg, km, costo_stimato, metodo)
                              VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                           (id_autista, data, partenza, arrivo, id_veicolo, carico, km, costo, metodo))
            id_giro = cursor.lastrowid
            for i in range(len(tappe)):
                cursor.execute("INSERT INTO tappe_giro (id_giro, ordine, indirizzo) VALUES (%s, %s, %s)",
                               (id_giro, i + 1, tappe[i]))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in insertGiroSalvato: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getGiriSalvati(mappaAutisti, mappaVeicoli):
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT g.*, t.ordine, t.indirizzo
                   FROM giri_salvati g
                   LEFT JOIN tappe_giro t ON g.id_giro = t.id_giro
                   ORDER BY g.data_giro DESC, g.id_giro, t.ordine"""
        risultati = []
        mappaGiri = {}
        try:
            cursor.execute(query)
            for row in cursor:
                if row["id_giro"] not in mappaGiri:
                    giro = GiroSalvato(row["id_giro"], mappaAutisti.get(row["id_autista"]), row["data_giro"],
                                       row["partenza"], row["arrivo"], mappaVeicoli.get(row["id_veicolo"]),
                                       float(row["carico_kg"]), float(row["km"]),
                                       float(row["costo_stimato"]), row["metodo"], [])
                    mappaGiri[row["id_giro"]] = giro
                    risultati.append(giro)
                if row["indirizzo"] is not None:
                    mappaGiri[row["id_giro"]].tappe.append(row["indirizzo"])
            return risultati
        except Exception as e:
            print(f"Errore in getGiriSalvati: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def updateFurgoniGiri(assegnazioni):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """UPDATE giri_salvati
                   SET id_veicolo = %s, costo_stimato = %s
                   WHERE id_giro = %s"""
        try:
            for id_giro, id_veicolo, costo in assegnazioni:
                cursor.execute(query, (id_veicolo, costo, id_giro))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in updateFurgoniGiri: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getUltimoPrezzoGasolio():
        conn = DBConnect.get_connection()
        if conn is None:
            return None
        cursor = conn.cursor(dictionary=True)
        query = """SELECT data_prezzo, prezzo, num_prezzi
                   FROM prezzi_gasolio
                   ORDER BY data_prezzo DESC
                   LIMIT 1"""
        try:
            cursor.execute(query)
            row = cursor.fetchone()
            if row is None:
                return None
            return row["data_prezzo"], float(row["prezzo"]), int(row["num_prezzi"])
        except Exception as e:
            print(f"Errore in getUltimoPrezzoGasolio: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def insertPrezzoGasolio(data, prezzo, num_prezzi):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """INSERT INTO prezzi_gasolio (data_prezzo, prezzo, num_prezzi)
                   VALUES (%s, %s, %s)"""
        try:
            cursor.execute(query, (data, round(prezzo, 3), num_prezzi))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in insertPrezzoGasolio: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def getPrezzoMedioRifornimenti():
        conn = DBConnect.get_connection()
        if conn is None:
            return None
        cursor = conn.cursor(dictionary=True)
        query = "SELECT SUM(costo) AS costo, SUM(litri) AS litri FROM rifornimenti"
        try:
            cursor.execute(query)
            row = cursor.fetchone()
            if row is None or row["litri"] is None or float(row["litri"]) == 0:
                return None
            return float(row["costo"]) / float(row["litri"])
        except Exception as e:
            print(f"Errore in getPrezzoMedioRifornimenti: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def updateCaricoGiro(id_giro, carico, id_veicolo, costo):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """UPDATE giri_salvati
                   SET carico_kg = %s, id_veicolo = %s, costo_stimato = %s
                   WHERE id_giro = %s"""
        try:
            cursor.execute(query, (carico, id_veicolo, costo, id_giro))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in updateCaricoGiro: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deleteGiroSalvato(id_giro):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM tappe_giro WHERE id_giro = %s", (id_giro,))
            cursor.execute("DELETE FROM giri_salvati WHERE id_giro = %s", (id_giro,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in deleteGiroSalvato: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def esisteTarga(targa, id_escluso):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor(dictionary=True)
        query = """SELECT COUNT(*) AS quanti
                   FROM veicoli
                   WHERE targa = %s AND id_veicolo <> %s"""
        try:
            cursor.execute(query, (targa, id_escluso))
            row = cursor.fetchone()
            return row["quanti"] > 0
        except Exception as e:
            print(f"Errore in esisteTarga: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def insertVeicolo(targa, modello, portata_kg, data_immatricolazione):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """INSERT INTO veicoli (id_veicolo, targa, modello, portata_kg, data_immatricolazione)
                   SELECT COALESCE(MAX(id_veicolo), 0) + 1, %s, %s, %s, %s
                   FROM veicoli"""
        try:
            cursor.execute(query, (targa, modello, portata_kg, data_immatricolazione))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in insertVeicolo: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def updateVeicolo(id_veicolo, targa, modello, portata_kg, data_immatricolazione):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """UPDATE veicoli
                   SET targa = %s, modello = %s, portata_kg = %s, data_immatricolazione = %s
                   WHERE id_veicolo = %s"""
        try:
            cursor.execute(query, (targa, modello, portata_kg, data_immatricolazione, id_veicolo))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in updateVeicolo: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deleteVeicolo(id_veicolo):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("""UPDATE autisti SET id_veicolo_vincolato = NULL, vincolo_attivo = 0
                              WHERE id_veicolo_vincolato = %s""", (id_veicolo,))
            cursor.execute("UPDATE giri_salvati SET id_veicolo = NULL WHERE id_veicolo = %s", (id_veicolo,))
            cursor.execute("DELETE FROM rifornimenti WHERE id_veicolo = %s", (id_veicolo,))
            cursor.execute("DELETE FROM guasti WHERE id_veicolo = %s", (id_veicolo,))
            cursor.execute("DELETE FROM scadenze WHERE id_veicolo = %s", (id_veicolo,))
            cursor.execute("DELETE FROM veicoli WHERE id_veicolo = %s", (id_veicolo,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in deleteVeicolo: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def esisteCodiceGiro(codice_giro, id_escluso):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor(dictionary=True)
        query = """SELECT COUNT(*) AS quanti
                   FROM autisti
                   WHERE codice_giro = %s AND id_autista <> %s"""
        try:
            cursor.execute(query, (codice_giro, id_escluso))
            row = cursor.fetchone()
            return row["quanti"] > 0
        except Exception as e:
            print(f"Errore in esisteCodiceGiro: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def insertAutista(codice_giro, nome, cognome, zona, id_veicolo_vincolato, vincolo_attivo):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """INSERT INTO autisti (id_autista, codice_giro, nome, cognome, zona,
                                        id_veicolo_vincolato, vincolo_attivo)
                   SELECT COALESCE(MAX(id_autista), 0) + 1, %s, %s, %s, %s, %s, %s
                   FROM autisti"""
        try:
            cursor.execute(query, (codice_giro, nome, cognome, zona, id_veicolo_vincolato, vincolo_attivo))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in insertAutista: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def updateAutista(id_autista, codice_giro, nome, cognome, zona, id_veicolo_vincolato, vincolo_attivo):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        query = """UPDATE autisti
                   SET codice_giro = %s, nome = %s, cognome = %s, zona = %s,
                       id_veicolo_vincolato = %s, vincolo_attivo = %s
                   WHERE id_autista = %s"""
        try:
            cursor.execute(query, (codice_giro, nome, cognome, zona, id_veicolo_vincolato, vincolo_attivo,
                                   id_autista))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in updateAutista: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deleteAutista(id_autista):
        conn = DBConnect.get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("""DELETE FROM tappe_giro
                              WHERE id_giro IN (SELECT id_giro FROM giri_salvati WHERE id_autista = %s)""",
                           (id_autista,))
            cursor.execute("DELETE FROM giri_salvati WHERE id_autista = %s", (id_autista,))
            cursor.execute("DELETE FROM assenze WHERE id_autista = %s", (id_autista,))
            cursor.execute("DELETE FROM autisti WHERE id_autista = %s", (id_autista,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Errore in deleteAutista: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()
