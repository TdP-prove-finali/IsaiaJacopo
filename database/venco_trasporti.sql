DROP DATABASE IF EXISTS venco_trasporti;
CREATE DATABASE venco_trasporti;
USE venco_trasporti;

CREATE TABLE veicoli (
    id_veicolo INT PRIMARY KEY,
    targa VARCHAR(10) NOT NULL UNIQUE,
    modello VARCHAR(50) NOT NULL,
    portata_kg INT NOT NULL,
    data_immatricolazione DATE NOT NULL
);

CREATE TABLE autisti (
    id_autista INT PRIMARY KEY,
    codice_giro VARCHAR(10) NOT NULL UNIQUE,
    nome VARCHAR(50) NOT NULL,
    cognome VARCHAR(50) NOT NULL,
    zona VARCHAR(100) NULL,
    id_veicolo_vincolato INT NULL,
    vincolo_attivo TINYINT(1) NOT NULL DEFAULT 0,
    FOREIGN KEY (id_veicolo_vincolato) REFERENCES veicoli(id_veicolo)
);

CREATE TABLE assenze (
    id_assenza INT PRIMARY KEY,
    id_autista INT NOT NULL,
    data_inizio DATE NOT NULL,
    data_fine DATE NOT NULL,
    motivo VARCHAR(50),
    FOREIGN KEY (id_autista) REFERENCES autisti(id_autista)
);

CREATE TABLE scadenze (
    id_scadenza INT PRIMARY KEY,
    id_veicolo INT NOT NULL,
    tipo VARCHAR(20) NOT NULL,
    data_scadenza DATE NOT NULL,
    costo DECIMAL(8,2) NOT NULL,
    FOREIGN KEY (id_veicolo) REFERENCES veicoli(id_veicolo)
);

CREATE TABLE guasti (
    id_guasto INT PRIMARY KEY,
    id_veicolo INT NOT NULL,
    data_inizio DATE NOT NULL,
    data_fine DATE NULL,
    descrizione VARCHAR(100),
    costo_riparazione DECIMAL(8,2) NOT NULL,
    FOREIGN KEY (id_veicolo) REFERENCES veicoli(id_veicolo)
);

CREATE TABLE rifornimenti (
    id_rifornimento INT PRIMARY KEY,
    id_veicolo INT NOT NULL,
    data_rifornimento DATE NOT NULL,
    litri DECIMAL(6,2) NOT NULL,
    costo DECIMAL(8,2) NOT NULL,
    km_contachilometri INT NOT NULL,
    FOREIGN KEY (id_veicolo) REFERENCES veicoli(id_veicolo)
);

CREATE TABLE punti_consegna (
    id_punto INT PRIMARY KEY,
    codice VARCHAR(10) NOT NULL UNIQUE,
    comune VARCHAR(50) NOT NULL,
    zona VARCHAR(30) NOT NULL,
    latitudine DECIMAL(8,5) NOT NULL,
    longitudine DECIMAL(8,5) NOT NULL,
    deposito TINYINT(1) NOT NULL DEFAULT 0
);

CREATE TABLE strade (
    id_punto_a INT NOT NULL,
    id_punto_b INT NOT NULL,
    distanza_km DECIMAL(6,2) NOT NULL,
    tempo_min DECIMAL(6,1) NOT NULL,
    PRIMARY KEY (id_punto_a, id_punto_b),
    FOREIGN KEY (id_punto_a) REFERENCES punti_consegna(id_punto),
    FOREIGN KEY (id_punto_b) REFERENCES punti_consegna(id_punto)
);

CREATE TABLE consegne (
    id_consegna INT PRIMARY KEY,
    id_punto INT NOT NULL,
    data_consegna DATE NOT NULL,
    materiale VARCHAR(50) NOT NULL,
    colli INT NOT NULL,
    peso_kg DECIMAL(6,1) NOT NULL,
    FOREIGN KEY (id_punto) REFERENCES punti_consegna(id_punto)
);

CREATE TABLE indirizzi (
    id_indirizzo INT AUTO_INCREMENT PRIMARY KEY,
    testo VARCHAR(200) NOT NULL UNIQUE,
    latitudine DECIMAL(9,6) NOT NULL,
    longitudine DECIMAL(9,6) NOT NULL
);

CREATE TABLE giri_salvati (
    id_giro INT AUTO_INCREMENT PRIMARY KEY,
    id_autista INT NOT NULL,
    data_giro DATE NOT NULL,
    partenza VARCHAR(200) NOT NULL,
    arrivo VARCHAR(200) NOT NULL,
    id_veicolo INT NULL,
    carico_kg DECIMAL(7,1) NOT NULL,
    km DECIMAL(7,2) NOT NULL,
    costo_stimato DECIMAL(8,2) NOT NULL,
    metodo VARCHAR(30) NOT NULL,
    FOREIGN KEY (id_autista) REFERENCES autisti(id_autista),
    FOREIGN KEY (id_veicolo) REFERENCES veicoli(id_veicolo)
);

CREATE TABLE prezzi_gasolio (
    data_prezzo DATE PRIMARY KEY,
    prezzo DECIMAL(5,3) NOT NULL,
    num_prezzi INT NOT NULL
);

CREATE TABLE tappe_giro (
    id_giro INT NOT NULL,
    ordine INT NOT NULL,
    indirizzo VARCHAR(200) NOT NULL,
    PRIMARY KEY (id_giro, ordine),
    FOREIGN KEY (id_giro) REFERENCES giri_salvati(id_giro)
);

INSERT INTO veicoli VALUES (1, 'GA412KT', 'Fiat Ducato', 1200, '2021-03-15');
INSERT INTO veicoli VALUES (2, 'GB775LM', 'Fiat Ducato', 1200, '2021-09-02');
INSERT INTO veicoli VALUES (3, 'FZ108RS', 'Iveco Daily', 1500, '2020-05-20');
INSERT INTO veicoli VALUES (4, 'GC330PX', 'Renault Master', 1100, '2022-02-11');
INSERT INTO veicoli VALUES (5, 'GD981AF', 'Ford Transit', 1000, '2023-01-18');
INSERT INTO veicoli VALUES (6, 'FY563HN', 'Iveco Daily', 1500, '2019-10-07');
INSERT INTO veicoli VALUES (7, 'GE204BD', 'Fiat Doblo Cargo', 650, '2024-04-22');
INSERT INTO veicoli VALUES (8, 'GF667CE', 'Ford Transit', 1000, '2024-11-05');

INSERT INTO autisti VALUES (1, 'MARBIA', 'Marco', 'Bianchi', 'Torino Centro - Crocetta, San Salvario', NULL, 0);
INSERT INTO autisti VALUES (2, 'LUCFER', 'Luca', 'Ferrero', 'Torino Nord - Barriera di Milano, Falchera', NULL, 0);
INSERT INTO autisti VALUES (3, 'ANDGAL', 'Andrea', 'Gallo', 'Cintura Nord - Venaria, Caselle, Cirie', 3, 0);
INSERT INTO autisti VALUES (4, 'PAORIN', 'Paolo', 'Rinaldi', 'Cintura Sud - Moncalieri, Nichelino', NULL, 0);
INSERT INTO autisti VALUES (5, 'LORPOL', 'Lorenzo', 'Polito', 'Cintura Ovest - Rivoli, Collegno', 4, 1);
INSERT INTO autisti VALUES (6, 'MATDOR', 'Matteo', 'Doria', 'Canavese - Chivasso, Ivrea', NULL, 0);
INSERT INTO autisti VALUES (7, 'GIUFON', 'Giulia', 'Fontana', NULL, NULL, 0);

INSERT INTO assenze VALUES (1, 3, '2026-11-04', '2026-11-06', 'Ferie');
INSERT INTO assenze VALUES (2, 5, '2026-11-09', '2026-11-10', 'Malattia');
INSERT INTO assenze VALUES (3, 7, '2026-11-02', '2026-11-02', 'Permesso');
INSERT INTO assenze VALUES (4, 1, '2026-11-12', '2026-11-13', 'Ferie');

INSERT INTO scadenze VALUES (1, 1, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (2, 1, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (3, 1, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (4, 2, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (5, 2, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (6, 2, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (7, 3, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (8, 3, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (9, 3, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (10, 4, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (11, 4, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (12, 4, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (13, 5, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (14, 5, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (15, 5, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (16, 6, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (17, 6, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (18, 6, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (19, 7, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (20, 7, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (21, 7, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (22, 8, 'Revisione', '2025-11-01', 79.0);
INSERT INTO scadenze VALUES (23, 8, 'Assicurazione', '2025-11-01', 1450.0);
INSERT INTO scadenze VALUES (24, 8, 'Tagliando', '2025-11-01', 380.0);
INSERT INTO scadenze VALUES (25, 1, 'Revisione', '2027-10-11', 79.0);
INSERT INTO scadenze VALUES (26, 1, 'Assicurazione', '2027-03-21', 1384.0);
INSERT INTO scadenze VALUES (27, 1, 'Tagliando', '2027-05-20', 510.0);
INSERT INTO scadenze VALUES (28, 2, 'Revisione', '2027-04-18', 79.0);
INSERT INTO scadenze VALUES (29, 2, 'Assicurazione', '2027-06-25', 1474.0);
INSERT INTO scadenze VALUES (30, 2, 'Tagliando', '2027-04-15', 474.0);
INSERT INTO scadenze VALUES (31, 3, 'Revisione', '2027-09-08', 79.0);
INSERT INTO scadenze VALUES (32, 3, 'Assicurazione', '2027-05-09', 1465.0);
INSERT INTO scadenze VALUES (33, 3, 'Tagliando', '2027-01-27', 449.0);
INSERT INTO scadenze VALUES (34, 4, 'Revisione', '2027-08-05', 79.0);
INSERT INTO scadenze VALUES (35, 4, 'Assicurazione', '2027-11-04', 1377.0);
INSERT INTO scadenze VALUES (36, 4, 'Tagliando', '2027-05-22', 482.0);
INSERT INTO scadenze VALUES (37, 5, 'Revisione', '2027-06-20', 79.0);
INSERT INTO scadenze VALUES (38, 5, 'Assicurazione', '2027-03-08', 1352.0);
INSERT INTO scadenze VALUES (39, 5, 'Tagliando', '2027-11-09', 320.0);
INSERT INTO scadenze VALUES (40, 6, 'Revisione', '2027-08-15', 79.0);
INSERT INTO scadenze VALUES (41, 6, 'Assicurazione', '2027-10-10', 1464.0);
INSERT INTO scadenze VALUES (42, 6, 'Tagliando', '2027-08-07', 361.0);
INSERT INTO scadenze VALUES (43, 7, 'Revisione', '2027-02-08', 79.0);
INSERT INTO scadenze VALUES (44, 7, 'Assicurazione', '2027-03-18', 1334.0);
INSERT INTO scadenze VALUES (45, 7, 'Tagliando', '2027-10-07', 348.0);
INSERT INTO scadenze VALUES (46, 8, 'Revisione', '2028-11-06', 79.0);
INSERT INTO scadenze VALUES (47, 8, 'Assicurazione', '2027-10-26', 1348.0);
INSERT INTO scadenze VALUES (48, 8, 'Tagliando', '2027-10-10', 414.0);

INSERT INTO guasti VALUES (1, 3, '2026-06-12', '2026-06-14', 'Sostituzione frizione', 1350.0);
INSERT INTO guasti VALUES (2, 6, '2026-07-03', '2026-07-08', 'Guasto turbina', 2100.0);
INSERT INTO guasti VALUES (3, 1, '2026-08-21', '2026-08-21', 'Foratura pneumatico', 140.0);
INSERT INTO guasti VALUES (4, 6, '2026-09-15', '2026-09-16', 'Batteria scarica', 210.0);
INSERT INTO guasti VALUES (5, 4, '2026-10-01', '2026-10-02', 'Pastiglie freni', 320.0);
INSERT INTO guasti VALUES (6, 2, '2026-11-03', '2026-11-05', 'Perdita olio motore', 680.0);
INSERT INTO guasti VALUES (7, 6, '2026-11-09', '2026-11-12', 'Avaria centralina', 890.0);
INSERT INTO guasti VALUES (8, 3, '2026-10-20', '2026-10-21', 'Sostituzione alternatore', 540.0);

INSERT INTO rifornimenti VALUES (1, 1, '2025-11-13', 40.83, 72.76, 79855);
INSERT INTO rifornimenti VALUES (2, 1, '2025-11-19', 53.05, 93.5, 80418);
INSERT INTO rifornimenti VALUES (3, 1, '2025-11-25', 57.56, 107.66, 80979);
INSERT INTO rifornimenti VALUES (4, 1, '2025-12-02', 71.2, 133.68, 81676);
INSERT INTO rifornimenti VALUES (5, 1, '2025-12-08', 48.84, 90.74, 82139);
INSERT INTO rifornimenti VALUES (6, 1, '2025-12-15', 36.76, 69.01, 82531);
INSERT INTO rifornimenti VALUES (7, 1, '2025-12-22', 48.2, 89.35, 83038);
INSERT INTO rifornimenti VALUES (8, 1, '2026-01-23', 49.72, 89.4, 83520);
INSERT INTO rifornimenti VALUES (9, 1, '2026-01-30', 46.83, 85.8, 84016);
INSERT INTO rifornimenti VALUES (10, 1, '2026-02-06', 52.19, 90.38, 84564);
INSERT INTO rifornimenti VALUES (11, 1, '2026-02-13', 56.22, 100.52, 85123);
INSERT INTO rifornimenti VALUES (12, 1, '2026-03-06', 45.67, 80.58, 85562);
INSERT INTO rifornimenti VALUES (13, 1, '2026-03-27', 43.46, 77.31, 85997);
INSERT INTO rifornimenti VALUES (14, 1, '2026-04-03', 60.33, 109.01, 86600);
INSERT INTO rifornimenti VALUES (15, 1, '2026-04-10', 63.41, 109.54, 87275);
INSERT INTO rifornimenti VALUES (16, 1, '2026-04-17', 37.54, 69.71, 87655);
INSERT INTO rifornimenti VALUES (17, 1, '2026-05-11', 46.32, 80.22, 88135);
INSERT INTO rifornimenti VALUES (18, 1, '2026-05-19', 55.06, 100.92, 88684);
INSERT INTO rifornimenti VALUES (19, 1, '2026-05-25', 52.55, 96.35, 89217);
INSERT INTO rifornimenti VALUES (20, 1, '2026-06-01', 59.41, 107.79, 89803);
INSERT INTO rifornimenti VALUES (21, 1, '2026-06-22', 58.03, 108.72, 90377);
INSERT INTO rifornimenti VALUES (22, 1, '2026-06-30', 64.12, 116.27, 91048);
INSERT INTO rifornimenti VALUES (23, 1, '2026-07-06', 51.02, 91.48, 91583);
INSERT INTO rifornimenti VALUES (24, 1, '2026-07-14', 69.53, 125.08, 92273);
INSERT INTO rifornimenti VALUES (25, 1, '2026-07-21', 48.24, 89.49, 92762);
INSERT INTO rifornimenti VALUES (26, 1, '2026-07-29', 46.98, 83.08, 93228);
INSERT INTO rifornimenti VALUES (27, 1, '2026-08-06', 70.57, 122.5, 93932);
INSERT INTO rifornimenti VALUES (28, 1, '2026-08-12', 50.81, 89.11, 94470);
INSERT INTO rifornimenti VALUES (29, 1, '2026-08-18', 38.18, 68.75, 94873);
INSERT INTO rifornimenti VALUES (30, 1, '2026-08-24', 59.6, 108.9, 95486);
INSERT INTO rifornimenti VALUES (31, 1, '2026-09-07', 56.68, 99.85, 96062);
INSERT INTO rifornimenti VALUES (32, 1, '2026-09-15', 39.83, 74.33, 96444);
INSERT INTO rifornimenti VALUES (33, 1, '2026-09-21', 56.33, 104.59, 97041);
INSERT INTO rifornimenti VALUES (34, 1, '2026-09-29', 63.19, 114.67, 97686);
INSERT INTO rifornimenti VALUES (35, 1, '2026-10-05', 57.07, 102.67, 98299);
INSERT INTO rifornimenti VALUES (36, 1, '2026-10-13', 66.53, 125.17, 98965);
INSERT INTO rifornimenti VALUES (37, 1, '2026-10-20', 71.46, 133.75, 99658);
INSERT INTO rifornimenti VALUES (38, 1, '2026-10-27', 64.48, 112.65, 100318);
INSERT INTO rifornimenti VALUES (39, 1, '2026-11-03', 57.92, 102.06, 100928);
INSERT INTO rifornimenti VALUES (40, 2, '2025-11-14', 64.95, 114.75, 96975);
INSERT INTO rifornimenti VALUES (41, 2, '2025-11-20', 51.28, 91.12, 97501);
INSERT INTO rifornimenti VALUES (42, 2, '2025-11-28', 40.43, 71.12, 97922);
INSERT INTO rifornimenti VALUES (43, 2, '2025-12-12', 46.41, 83.04, 98411);
INSERT INTO rifornimenti VALUES (44, 2, '2026-01-09', 51.68, 92.3, 98896);
INSERT INTO rifornimenti VALUES (45, 2, '2026-04-13', 69.89, 130.87, 99555);
INSERT INTO rifornimenti VALUES (46, 2, '2026-04-20', 48.25, 86.97, 100047);
INSERT INTO rifornimenti VALUES (47, 2, '2026-04-27', 57.44, 106.6, 100599);
INSERT INTO rifornimenti VALUES (48, 2, '2026-05-05', 49.49, 92.86, 101063);
INSERT INTO rifornimenti VALUES (49, 2, '2026-05-13', 61.6, 110.08, 101716);
INSERT INTO rifornimenti VALUES (50, 2, '2026-05-21', 67.83, 124.08, 102435);
INSERT INTO rifornimenti VALUES (51, 2, '2026-05-27', 59.56, 105.07, 103051);
INSERT INTO rifornimenti VALUES (52, 2, '2026-06-03', 49.2, 87.45, 103539);
INSERT INTO rifornimenti VALUES (53, 2, '2026-06-10', 54.98, 102.34, 104061);
INSERT INTO rifornimenti VALUES (54, 2, '2026-06-17', 42.54, 78.59, 104482);
INSERT INTO rifornimenti VALUES (55, 2, '2026-06-23', 54.41, 94.21, 105041);
INSERT INTO rifornimenti VALUES (56, 2, '2026-07-01', 42.14, 79.29, 105441);
INSERT INTO rifornimenti VALUES (57, 2, '2026-07-07', 40.3, 70.96, 105831);
INSERT INTO rifornimenti VALUES (58, 2, '2026-07-14', 44.88, 78.86, 106269);
INSERT INTO rifornimenti VALUES (59, 2, '2026-07-22', 53.94, 94.31, 106780);
INSERT INTO rifornimenti VALUES (60, 2, '2026-07-30', 46.3, 80.93, 107218);
INSERT INTO rifornimenti VALUES (61, 2, '2026-08-06', 44.67, 83.89, 107653);
INSERT INTO rifornimenti VALUES (62, 2, '2026-08-14', 57.17, 105.27, 108225);
INSERT INTO rifornimenti VALUES (63, 2, '2026-08-20', 71.3, 130.24, 108908);
INSERT INTO rifornimenti VALUES (64, 2, '2026-08-26', 57.04, 103.93, 109442);
INSERT INTO rifornimenti VALUES (65, 2, '2026-09-01', 70.77, 125.9, 110111);
INSERT INTO rifornimenti VALUES (66, 2, '2026-09-08', 71.47, 129.08, 110829);
INSERT INTO rifornimenti VALUES (67, 2, '2026-09-15', 41.23, 76.67, 111215);
INSERT INTO rifornimenti VALUES (68, 2, '2026-09-21', 65.2, 119.19, 111816);
INSERT INTO rifornimenti VALUES (69, 2, '2026-09-28', 46.04, 84.94, 112274);
INSERT INTO rifornimenti VALUES (70, 2, '2026-10-06', 53.49, 100.36, 112792);
INSERT INTO rifornimenti VALUES (71, 2, '2026-10-13', 62.13, 114.58, 113410);
INSERT INTO rifornimenti VALUES (72, 2, '2026-10-20', 58.22, 108.37, 113955);
INSERT INTO rifornimenti VALUES (73, 2, '2026-10-26', 56.0, 98.65, 114477);
INSERT INTO rifornimenti VALUES (74, 2, '2026-11-02', 69.23, 123.54, 115148);
INSERT INTO rifornimenti VALUES (75, 3, '2025-11-11', 68.97, 127.98, 103229);
INSERT INTO rifornimenti VALUES (76, 3, '2025-11-18', 63.32, 116.46, 103752);
INSERT INTO rifornimenti VALUES (77, 3, '2025-11-25', 70.51, 132.65, 104416);
INSERT INTO rifornimenti VALUES (78, 3, '2025-12-01', 59.52, 107.32, 104919);
INSERT INTO rifornimenti VALUES (79, 3, '2025-12-15', 72.93, 131.53, 105542);
INSERT INTO rifornimenti VALUES (80, 3, '2026-01-09', 69.18, 122.59, 106129);
INSERT INTO rifornimenti VALUES (81, 3, '2026-02-16', 62.99, 116.34, 106685);
INSERT INTO rifornimenti VALUES (82, 3, '2026-02-23', 66.1, 116.74, 107245);
INSERT INTO rifornimenti VALUES (83, 3, '2026-03-02', 53.83, 94.34, 107743);
INSERT INTO rifornimenti VALUES (84, 3, '2026-03-16', 79.97, 146.93, 108397);
INSERT INTO rifornimenti VALUES (85, 3, '2026-04-27', 83.57, 151.2, 109078);
INSERT INTO rifornimenti VALUES (86, 3, '2026-05-04', 51.83, 91.76, 109509);
INSERT INTO rifornimenti VALUES (87, 3, '2026-05-11', 52.37, 96.38, 109980);
INSERT INTO rifornimenti VALUES (88, 3, '2026-06-05', 73.6, 138.41, 110643);
INSERT INTO rifornimenti VALUES (89, 3, '2026-06-26', 44.71, 80.47, 111029);
INSERT INTO rifornimenti VALUES (90, 3, '2026-07-03', 60.48, 104.56, 111583);
INSERT INTO rifornimenti VALUES (91, 3, '2026-07-10', 52.59, 94.04, 112021);
INSERT INTO rifornimenti VALUES (92, 3, '2026-07-16', 78.83, 136.3, 112696);
INSERT INTO rifornimenti VALUES (93, 3, '2026-07-22', 81.66, 141.64, 113364);
INSERT INTO rifornimenti VALUES (94, 3, '2026-07-28', 50.85, 91.06, 113804);
INSERT INTO rifornimenti VALUES (95, 3, '2026-08-05', 76.48, 138.33, 114500);
INSERT INTO rifornimenti VALUES (96, 3, '2026-08-12', 67.33, 122.54, 115106);
INSERT INTO rifornimenti VALUES (97, 3, '2026-08-19', 62.04, 107.34, 115642);
INSERT INTO rifornimenti VALUES (98, 3, '2026-08-27', 52.56, 92.25, 116072);
INSERT INTO rifornimenti VALUES (99, 3, '2026-09-02', 60.42, 105.53, 116587);
INSERT INTO rifornimenti VALUES (100, 3, '2026-09-08', 71.03, 122.21, 117249);
INSERT INTO rifornimenti VALUES (101, 3, '2026-09-15', 78.01, 134.62, 117933);
INSERT INTO rifornimenti VALUES (102, 3, '2026-09-22', 61.85, 111.16, 118457);
INSERT INTO rifornimenti VALUES (103, 3, '2026-09-30', 60.79, 112.7, 118956);
INSERT INTO rifornimenti VALUES (104, 3, '2026-10-08', 79.9, 150.11, 119637);
INSERT INTO rifornimenti VALUES (105, 3, '2026-10-15', 50.52, 92.45, 120075);
INSERT INTO rifornimenti VALUES (106, 3, '2026-10-22', 48.47, 84.74, 120527);
INSERT INTO rifornimenti VALUES (107, 3, '2026-10-29', 81.28, 147.66, 121211);
INSERT INTO rifornimenti VALUES (108, 3, '2026-11-05', 65.32, 120.0, 121815);
INSERT INTO rifornimenti VALUES (109, 4, '2025-11-12', 66.23, 118.84, 113393);
INSERT INTO rifornimenti VALUES (110, 4, '2025-11-20', 43.81, 80.83, 113793);
INSERT INTO rifornimenti VALUES (111, 4, '2025-11-28', 48.86, 85.95, 114301);
INSERT INTO rifornimenti VALUES (112, 4, '2025-12-22', 43.38, 79.57, 114691);
INSERT INTO rifornimenti VALUES (113, 4, '2025-12-29', 65.08, 120.3, 115366);
INSERT INTO rifornimenti VALUES (114, 4, '2026-01-05', 68.28, 128.07, 116011);
INSERT INTO rifornimenti VALUES (115, 4, '2026-01-19', 63.68, 114.84, 116614);
INSERT INTO rifornimenti VALUES (116, 4, '2026-03-09', 47.22, 83.86, 117047);
INSERT INTO rifornimenti VALUES (117, 4, '2026-03-17', 63.45, 119.34, 117680);
INSERT INTO rifornimenti VALUES (118, 4, '2026-03-25', 40.92, 72.57, 118078);
INSERT INTO rifornimenti VALUES (119, 4, '2026-04-01', 48.63, 86.99, 118517);
INSERT INTO rifornimenti VALUES (120, 4, '2026-04-09', 40.26, 72.96, 118897);
INSERT INTO rifornimenti VALUES (121, 4, '2026-04-16', 40.17, 71.56, 119304);
INSERT INTO rifornimenti VALUES (122, 4, '2026-04-23', 71.83, 124.18, 120004);
INSERT INTO rifornimenti VALUES (123, 4, '2026-04-30', 64.66, 114.37, 120665);
INSERT INTO rifornimenti VALUES (124, 4, '2026-05-08', 61.33, 115.64, 121293);
INSERT INTO rifornimenti VALUES (125, 4, '2026-05-22', 46.37, 79.87, 121754);
INSERT INTO rifornimenti VALUES (126, 4, '2026-05-29', 42.38, 78.96, 122181);
INSERT INTO rifornimenti VALUES (127, 4, '2026-06-04', 68.02, 124.48, 122797);
INSERT INTO rifornimenti VALUES (128, 4, '2026-06-10', 69.98, 123.83, 123432);
INSERT INTO rifornimenti VALUES (129, 4, '2026-06-18', 53.05, 95.59, 123951);
INSERT INTO rifornimenti VALUES (130, 4, '2026-06-25', 51.84, 90.43, 124455);
INSERT INTO rifornimenti VALUES (131, 4, '2026-07-01', 71.1, 132.92, 125141);
INSERT INTO rifornimenti VALUES (132, 4, '2026-07-07', 56.13, 104.69, 125662);
INSERT INTO rifornimenti VALUES (133, 4, '2026-07-14', 63.85, 109.85, 126301);
INSERT INTO rifornimenti VALUES (134, 4, '2026-07-22', 57.84, 105.19, 126833);
INSERT INTO rifornimenti VALUES (135, 4, '2026-07-30', 68.77, 123.5, 127463);
INSERT INTO rifornimenti VALUES (136, 4, '2026-08-06', 56.11, 103.8, 128019);
INSERT INTO rifornimenti VALUES (137, 4, '2026-08-13', 67.55, 126.18, 128632);
INSERT INTO rifornimenti VALUES (138, 4, '2026-08-21', 52.52, 92.42, 129134);
INSERT INTO rifornimenti VALUES (139, 4, '2026-08-28', 40.48, 72.89, 129536);
INSERT INTO rifornimenti VALUES (140, 4, '2026-09-04', 64.08, 118.85, 130113);
INSERT INTO rifornimenti VALUES (141, 4, '2026-09-18', 70.07, 122.03, 130746);
INSERT INTO rifornimenti VALUES (142, 4, '2026-10-09', 58.88, 110.4, 131351);
INSERT INTO rifornimenti VALUES (143, 4, '2026-10-15', 46.26, 84.72, 131804);
INSERT INTO rifornimenti VALUES (144, 4, '2026-10-21', 43.07, 81.18, 132222);
INSERT INTO rifornimenti VALUES (145, 4, '2026-10-28', 74.44, 136.26, 132921);
INSERT INTO rifornimenti VALUES (146, 4, '2026-11-04', 66.38, 117.76, 133574);
INSERT INTO rifornimenti VALUES (147, 5, '2025-11-14', 37.04, 65.18, 55000);
INSERT INTO rifornimenti VALUES (148, 5, '2025-12-05', 38.58, 67.0, 55426);
INSERT INTO rifornimenti VALUES (149, 5, '2026-01-09', 51.68, 89.29, 55959);
INSERT INTO rifornimenti VALUES (150, 5, '2026-01-15', 47.45, 85.08, 56489);
INSERT INTO rifornimenti VALUES (151, 5, '2026-01-21', 58.76, 107.87, 57140);
INSERT INTO rifornimenti VALUES (152, 5, '2026-01-27', 40.64, 74.11, 57607);
INSERT INTO rifornimenti VALUES (153, 5, '2026-02-03', 65.49, 118.18, 58304);
INSERT INTO rifornimenti VALUES (154, 5, '2026-02-11', 39.77, 72.72, 58757);
INSERT INTO rifornimenti VALUES (155, 5, '2026-02-18', 47.8, 89.53, 59267);
INSERT INTO rifornimenti VALUES (156, 5, '2026-02-25', 49.47, 86.42, 59794);
INSERT INTO rifornimenti VALUES (157, 5, '2026-03-04', 54.55, 96.6, 60350);
INSERT INTO rifornimenti VALUES (158, 5, '2026-03-11', 46.16, 81.77, 60858);
INSERT INTO rifornimenti VALUES (159, 5, '2026-03-18', 53.98, 96.34, 61485);
INSERT INTO rifornimenti VALUES (160, 5, '2026-03-25', 59.76, 109.9, 62159);
INSERT INTO rifornimenti VALUES (161, 5, '2026-03-31', 64.55, 111.12, 62876);
INSERT INTO rifornimenti VALUES (162, 5, '2026-04-08', 39.31, 72.59, 63281);
INSERT INTO rifornimenti VALUES (163, 5, '2026-04-15', 46.18, 82.19, 63778);
INSERT INTO rifornimenti VALUES (164, 5, '2026-04-23', 44.41, 81.5, 64255);
INSERT INTO rifornimenti VALUES (165, 5, '2026-05-01', 67.34, 117.4, 64972);
INSERT INTO rifornimenti VALUES (166, 5, '2026-05-07', 65.51, 116.12, 65673);
INSERT INTO rifornimenti VALUES (167, 5, '2026-05-14', 36.74, 67.76, 66070);
INSERT INTO rifornimenti VALUES (168, 5, '2026-05-20', 47.31, 84.71, 66601);
INSERT INTO rifornimenti VALUES (169, 5, '2026-05-26', 42.63, 79.67, 67048);
INSERT INTO rifornimenti VALUES (170, 5, '2026-06-02', 59.55, 105.19, 67699);
INSERT INTO rifornimenti VALUES (171, 5, '2026-06-08', 49.62, 93.31, 68210);
INSERT INTO rifornimenti VALUES (172, 5, '2026-06-15', 52.87, 95.15, 68763);
INSERT INTO rifornimenti VALUES (173, 5, '2026-07-03', 57.04, 105.9, 69346);
INSERT INTO rifornimenti VALUES (174, 5, '2026-07-10', 40.65, 70.01, 69772);
INSERT INTO rifornimenti VALUES (175, 5, '2026-07-24', 54.87, 101.37, 70384);
INSERT INTO rifornimenti VALUES (176, 5, '2026-07-31', 61.0, 111.53, 71063);
INSERT INTO rifornimenti VALUES (177, 5, '2026-08-07', 40.82, 73.48, 71498);
INSERT INTO rifornimenti VALUES (178, 5, '2026-09-07', 46.08, 84.24, 71991);
INSERT INTO rifornimenti VALUES (179, 5, '2026-09-14', 49.92, 86.86, 72525);
INSERT INTO rifornimenti VALUES (180, 5, '2026-10-16', 37.68, 68.26, 72954);
INSERT INTO rifornimenti VALUES (181, 5, '2026-10-23', 54.89, 103.28, 73566);
INSERT INTO rifornimenti VALUES (182, 6, '2025-11-11', 74.26, 138.26, 137575);
INSERT INTO rifornimenti VALUES (183, 6, '2025-11-19', 76.82, 135.78, 138163);
INSERT INTO rifornimenti VALUES (184, 6, '2025-11-27', 66.82, 119.98, 138732);
INSERT INTO rifornimenti VALUES (185, 6, '2025-12-03', 65.13, 119.62, 139297);
INSERT INTO rifornimenti VALUES (186, 6, '2025-12-11', 85.22, 152.34, 140007);
INSERT INTO rifornimenti VALUES (187, 6, '2025-12-17', 57.83, 107.56, 140449);
INSERT INTO rifornimenti VALUES (188, 6, '2025-12-23', 84.37, 154.29, 141168);
INSERT INTO rifornimenti VALUES (189, 6, '2025-12-29', 51.78, 91.21, 141573);
INSERT INTO rifornimenti VALUES (190, 6, '2026-01-12', 55.64, 102.93, 142058);
INSERT INTO rifornimenti VALUES (191, 6, '2026-01-26', 62.89, 110.65, 142548);
INSERT INTO rifornimenti VALUES (192, 6, '2026-02-09', 45.16, 85.23, 142929);
INSERT INTO rifornimenti VALUES (193, 6, '2026-02-23', 65.06, 113.12, 143437);
INSERT INTO rifornimenti VALUES (194, 6, '2026-03-13', 72.02, 126.78, 144000);
INSERT INTO rifornimenti VALUES (195, 6, '2026-03-20', 45.26, 78.25, 144388);
INSERT INTO rifornimenti VALUES (196, 6, '2026-06-08', 52.95, 93.07, 144823);
INSERT INTO rifornimenti VALUES (197, 6, '2026-06-16', 50.96, 95.53, 145225);
INSERT INTO rifornimenti VALUES (198, 6, '2026-06-24', 76.86, 140.61, 145871);
INSERT INTO rifornimenti VALUES (199, 6, '2026-06-30', 54.14, 100.92, 146282);
INSERT INTO rifornimenti VALUES (200, 6, '2026-07-07', 53.26, 99.84, 146717);
INSERT INTO rifornimenti VALUES (201, 6, '2026-07-13', 50.25, 87.69, 147138);
INSERT INTO rifornimenti VALUES (202, 6, '2026-08-03', 87.42, 160.94, 147842);
INSERT INTO rifornimenti VALUES (203, 6, '2026-08-10', 84.37, 151.63, 148527);
INSERT INTO rifornimenti VALUES (204, 6, '2026-08-18', 69.16, 127.22, 149127);
INSERT INTO rifornimenti VALUES (205, 6, '2026-08-26', 92.35, 167.5, 149840);
INSERT INTO rifornimenti VALUES (206, 6, '2026-09-01', 73.03, 128.46, 150440);
INSERT INTO rifornimenti VALUES (207, 6, '2026-09-08', 73.9, 136.28, 151052);
INSERT INTO rifornimenti VALUES (208, 6, '2026-09-15', 71.27, 125.67, 151650);
INSERT INTO rifornimenti VALUES (209, 6, '2026-09-21', 71.34, 132.79, 152272);
INSERT INTO rifornimenti VALUES (210, 6, '2026-10-26', 73.14, 132.72, 152842);
INSERT INTO rifornimenti VALUES (211, 6, '2026-11-03', 82.53, 151.36, 153509);
INSERT INTO rifornimenti VALUES (212, 7, '2025-11-13', 30.56, 55.68, 26992);
INSERT INTO rifornimenti VALUES (213, 7, '2025-11-20', 30.82, 54.12, 27425);
INSERT INTO rifornimenti VALUES (214, 7, '2025-11-28', 42.23, 73.41, 28051);
INSERT INTO rifornimenti VALUES (215, 7, '2025-12-19', 37.13, 68.96, 28573);
INSERT INTO rifornimenti VALUES (216, 7, '2026-01-12', 50.3, 91.72, 29282);
INSERT INTO rifornimenti VALUES (217, 7, '2026-01-20', 33.75, 59.62, 29798);
INSERT INTO rifornimenti VALUES (218, 7, '2026-01-27', 38.04, 66.6, 30351);
INSERT INTO rifornimenti VALUES (219, 7, '2026-02-02', 48.17, 83.42, 31020);
INSERT INTO rifornimenti VALUES (220, 7, '2026-02-10', 53.01, 92.01, 31724);
INSERT INTO rifornimenti VALUES (221, 7, '2026-02-18', 33.83, 60.8, 32214);
INSERT INTO rifornimenti VALUES (222, 7, '2026-02-24', 38.9, 69.06, 32783);
INSERT INTO rifornimenti VALUES (223, 7, '2026-03-04', 45.2, 78.16, 33468);
INSERT INTO rifornimenti VALUES (224, 7, '2026-03-10', 45.67, 79.19, 34164);
INSERT INTO rifornimenti VALUES (225, 7, '2026-03-17', 49.94, 91.05, 34882);
INSERT INTO rifornimenti VALUES (226, 7, '2026-03-24', 34.96, 63.18, 35401);
INSERT INTO rifornimenti VALUES (227, 7, '2026-03-31', 39.76, 72.97, 36001);
INSERT INTO rifornimenti VALUES (228, 7, '2026-04-08', 44.43, 78.75, 36630);
INSERT INTO rifornimenti VALUES (229, 7, '2026-04-14', 43.9, 75.92, 37212);
INSERT INTO rifornimenti VALUES (230, 7, '2026-04-20', 40.06, 74.14, 37746);
INSERT INTO rifornimenti VALUES (231, 7, '2026-04-27', 36.19, 62.3, 38274);
INSERT INTO rifornimenti VALUES (232, 7, '2026-05-05', 40.17, 71.68, 38874);
INSERT INTO rifornimenti VALUES (233, 7, '2026-05-13', 34.97, 65.09, 39371);
INSERT INTO rifornimenti VALUES (234, 7, '2026-05-20', 28.82, 53.2, 39787);
INSERT INTO rifornimenti VALUES (235, 7, '2026-05-27', 27.2, 47.15, 40176);
INSERT INTO rifornimenti VALUES (236, 7, '2026-06-03', 46.92, 83.92, 40850);
INSERT INTO rifornimenti VALUES (237, 7, '2026-06-11', 40.41, 72.28, 41443);
INSERT INTO rifornimenti VALUES (238, 7, '2026-06-18', 34.33, 62.66, 41910);
INSERT INTO rifornimenti VALUES (239, 7, '2026-06-26', 37.3, 69.52, 42475);
INSERT INTO rifornimenti VALUES (240, 7, '2026-07-02', 42.98, 77.76, 43078);
INSERT INTO rifornimenti VALUES (241, 7, '2026-07-09', 39.24, 68.97, 43616);
INSERT INTO rifornimenti VALUES (242, 7, '2026-07-15', 29.52, 51.35, 44035);
INSERT INTO rifornimenti VALUES (243, 7, '2026-07-23', 35.74, 63.59, 44514);
INSERT INTO rifornimenti VALUES (244, 7, '2026-07-31', 52.3, 92.05, 45224);
INSERT INTO rifornimenti VALUES (245, 7, '2026-08-06', 34.32, 62.55, 45735);
INSERT INTO rifornimenti VALUES (246, 7, '2026-08-14', 27.99, 51.82, 46153);
INSERT INTO rifornimenti VALUES (247, 7, '2026-08-21', 45.05, 83.31, 46770);
INSERT INTO rifornimenti VALUES (248, 7, '2026-08-28', 48.07, 90.74, 47439);
INSERT INTO rifornimenti VALUES (249, 7, '2026-09-04', 47.96, 86.08, 48140);
INSERT INTO rifornimenti VALUES (250, 7, '2026-09-11', 43.47, 80.65, 48746);
INSERT INTO rifornimenti VALUES (251, 7, '2026-09-25', 39.44, 69.92, 49306);
INSERT INTO rifornimenti VALUES (252, 7, '2026-10-02', 26.21, 48.79, 49705);
INSERT INTO rifornimenti VALUES (253, 7, '2026-10-08', 52.66, 98.24, 50415);
INSERT INTO rifornimenti VALUES (254, 7, '2026-10-16', 48.17, 86.64, 51099);
INSERT INTO rifornimenti VALUES (255, 8, '2025-11-11', 49.42, 89.22, 34276);
INSERT INTO rifornimenti VALUES (256, 8, '2025-11-17', 51.33, 96.14, 34886);
INSERT INTO rifornimenti VALUES (257, 8, '2025-11-24', 37.86, 66.23, 35309);
INSERT INTO rifornimenti VALUES (258, 8, '2025-12-08', 57.98, 104.9, 35913);
INSERT INTO rifornimenti VALUES (259, 8, '2025-12-16', 40.4, 75.79, 36374);
INSERT INTO rifornimenti VALUES (260, 8, '2025-12-23', 54.84, 100.66, 36963);
INSERT INTO rifornimenti VALUES (261, 8, '2025-12-29', 64.26, 111.25, 37666);
INSERT INTO rifornimenti VALUES (262, 8, '2026-01-12', 49.95, 92.05, 38243);
INSERT INTO rifornimenti VALUES (263, 8, '2026-01-20', 64.97, 115.42, 38931);
INSERT INTO rifornimenti VALUES (264, 8, '2026-01-28', 60.87, 108.31, 39650);
INSERT INTO rifornimenti VALUES (265, 8, '2026-02-05', 63.27, 115.23, 40369);
INSERT INTO rifornimenti VALUES (266, 8, '2026-02-11', 48.54, 88.81, 40907);
INSERT INTO rifornimenti VALUES (267, 8, '2026-02-18', 40.81, 75.95, 41352);
INSERT INTO rifornimenti VALUES (268, 8, '2026-02-26', 54.53, 100.0, 42001);
INSERT INTO rifornimenti VALUES (269, 8, '2026-03-06', 46.9, 83.14, 42566);
INSERT INTO rifornimenti VALUES (270, 8, '2026-03-12', 52.86, 95.3, 43120);
INSERT INTO rifornimenti VALUES (271, 8, '2026-03-18', 38.18, 67.58, 43570);
INSERT INTO rifornimenti VALUES (272, 8, '2026-03-24', 59.47, 110.72, 44209);
INSERT INTO rifornimenti VALUES (273, 8, '2026-04-01', 36.55, 68.31, 44608);
INSERT INTO rifornimenti VALUES (274, 8, '2026-04-09', 40.56, 70.83, 45055);
INSERT INTO rifornimenti VALUES (275, 8, '2026-04-15', 65.41, 114.34, 45754);
INSERT INTO rifornimenti VALUES (276, 8, '2026-04-22', 35.48, 65.1, 46156);
INSERT INTO rifornimenti VALUES (277, 8, '2026-04-28', 55.19, 101.98, 46763);
INSERT INTO rifornimenti VALUES (278, 8, '2026-05-05', 44.86, 79.52, 47262);
INSERT INTO rifornimenti VALUES (279, 8, '2026-05-12', 42.0, 79.0, 47741);
INSERT INTO rifornimenti VALUES (280, 8, '2026-05-19', 57.31, 106.16, 48357);
INSERT INTO rifornimenti VALUES (281, 8, '2026-05-27', 57.43, 100.37, 49007);
INSERT INTO rifornimenti VALUES (282, 8, '2026-06-02', 58.3, 102.76, 49696);
INSERT INTO rifornimenti VALUES (283, 8, '2026-06-10', 59.12, 107.26, 50322);
INSERT INTO rifornimenti VALUES (284, 8, '2026-06-16', 60.62, 107.21, 50966);
INSERT INTO rifornimenti VALUES (285, 8, '2026-06-22', 46.07, 83.26, 51485);
INSERT INTO rifornimenti VALUES (286, 8, '2026-06-29', 40.64, 71.44, 51911);
INSERT INTO rifornimenti VALUES (287, 8, '2026-07-06', 53.12, 95.11, 52469);
INSERT INTO rifornimenti VALUES (288, 8, '2026-07-13', 55.9, 99.83, 53106);
INSERT INTO rifornimenti VALUES (289, 8, '2026-08-07', 51.69, 96.28, 53649);
INSERT INTO rifornimenti VALUES (290, 8, '2026-08-28', 37.48, 70.3, 54099);
INSERT INTO rifornimenti VALUES (291, 8, '2026-09-04', 41.9, 75.41, 54550);
INSERT INTO rifornimenti VALUES (292, 8, '2026-09-18', 34.87, 61.25, 54970);
INSERT INTO rifornimenti VALUES (293, 8, '2026-09-24', 62.91, 114.72, 55630);
INSERT INTO rifornimenti VALUES (294, 8, '2026-10-01', 40.61, 71.48, 56066);
INSERT INTO rifornimenti VALUES (295, 8, '2026-10-07', 34.73, 63.5, 56470);
INSERT INTO rifornimenti VALUES (296, 8, '2026-10-15', 51.34, 95.6, 57084);
INSERT INTO rifornimenti VALUES (297, 8, '2026-10-22', 61.6, 112.57, 57769);
INSERT INTO rifornimenti VALUES (298, 8, '2026-10-30', 46.46, 82.21, 58272);
INSERT INTO rifornimenti VALUES (299, 8, '2026-11-05', 60.71, 110.31, 58966);

INSERT INTO punti_consegna VALUES (1, 'DEP', 'Settimo Torinese', 'Deposito', 45.129, 7.748, 1);
INSERT INTO punti_consegna VALUES (2, 'PC01', 'Torino', 'Torino', 45.07727, 7.65365, 0);
INSERT INTO punti_consegna VALUES (3, 'PC02', 'Torino', 'Torino', 45.05905, 7.66752, 0);
INSERT INTO punti_consegna VALUES (4, 'PC03', 'Torino', 'Torino', 45.08212, 7.69927, 0);
INSERT INTO punti_consegna VALUES (5, 'PC04', 'Torino', 'Torino', 45.08991, 7.65799, 0);
INSERT INTO punti_consegna VALUES (6, 'PC05', 'Torino', 'Torino', 45.0664, 7.65399, 0);
INSERT INTO punti_consegna VALUES (7, 'PC06', 'Torino', 'Torino', 45.05623, 7.68727, 0);
INSERT INTO punti_consegna VALUES (8, 'PC07', 'Torino', 'Torino', 45.04663, 7.66582, 0);
INSERT INTO punti_consegna VALUES (9, 'PC08', 'Torino', 'Torino', 45.07779, 7.69005, 0);
INSERT INTO punti_consegna VALUES (10, 'PC09', 'Torino', 'Torino', 45.05632, 7.69315, 0);
INSERT INTO punti_consegna VALUES (11, 'PC10', 'Torino', 'Torino', 45.08577, 7.65235, 0);
INSERT INTO punti_consegna VALUES (12, 'PC11', 'Moncalieri', 'Cintura Sud', 45.00305, 7.68448, 0);
INSERT INTO punti_consegna VALUES (13, 'PC12', 'Nichelino', 'Cintura Sud', 44.99332, 7.64315, 0);
INSERT INTO punti_consegna VALUES (14, 'PC13', 'Trofarello', 'Cintura Sud', 44.98766, 7.74337, 0);
INSERT INTO punti_consegna VALUES (15, 'PC14', 'Vinovo', 'Cintura Sud', 44.94274, 7.62997, 0);
INSERT INTO punti_consegna VALUES (16, 'PC15', 'Candiolo', 'Cintura Sud', 44.96178, 7.60204, 0);
INSERT INTO punti_consegna VALUES (17, 'PC16', 'Carmagnola', 'Cintura Sud', 44.84816, 7.7204, 0);
INSERT INTO punti_consegna VALUES (18, 'PC17', 'Collegno', 'Cintura Ovest', 45.07809, 7.57693, 0);
INSERT INTO punti_consegna VALUES (19, 'PC18', 'Grugliasco', 'Cintura Ovest', 45.06703, 7.57752, 0);
INSERT INTO punti_consegna VALUES (20, 'PC19', 'Rivoli', 'Cintura Ovest', 45.07364, 7.51619, 0);
INSERT INTO punti_consegna VALUES (21, 'PC20', 'Beinasco', 'Cintura Ovest', 45.02589, 7.58777, 0);
INSERT INTO punti_consegna VALUES (22, 'PC21', 'Orbassano', 'Cintura Ovest', 45.00794, 7.53246, 0);
INSERT INTO punti_consegna VALUES (23, 'PC22', 'Piossasco', 'Cintura Ovest', 44.98682, 7.46089, 0);
INSERT INTO punti_consegna VALUES (24, 'PC23', 'Alpignano', 'Cintura Ovest', 45.09064, 7.52133, 0);
INSERT INTO punti_consegna VALUES (25, 'PC24', 'Pianezza', 'Cintura Ovest', 45.09681, 7.54578, 0);
INSERT INTO punti_consegna VALUES (26, 'PC25', 'Avigliana', 'Cintura Ovest', 45.08009, 7.39565, 0);
INSERT INTO punti_consegna VALUES (27, 'PC26', 'Venaria Reale', 'Cintura Nord', 45.12496, 7.6281, 0);
INSERT INTO punti_consegna VALUES (28, 'PC27', 'Druento', 'Cintura Nord', 45.13114, 7.58137, 0);
INSERT INTO punti_consegna VALUES (29, 'PC28', 'Borgaro Torinese', 'Cintura Nord', 45.15118, 7.65909, 0);
INSERT INTO punti_consegna VALUES (30, 'PC29', 'Caselle Torinese', 'Cintura Nord', 45.17537, 7.64929, 0);
INSERT INTO punti_consegna VALUES (31, 'PC30', 'Cirie', 'Cintura Nord', 45.23031, 7.59979, 0);
INSERT INTO punti_consegna VALUES (32, 'PC31', 'Leini', 'Cintura Nord', 45.18692, 7.7154, 0);
INSERT INTO punti_consegna VALUES (33, 'PC32', 'Volpiano', 'Cintura Nord', 45.20146, 7.77885, 0);
INSERT INTO punti_consegna VALUES (34, 'PC33', 'Settimo Torinese', 'Cintura Est', 45.14004, 7.77296, 0);
INSERT INTO punti_consegna VALUES (35, 'PC34', 'San Mauro Torinese', 'Cintura Est', 45.10083, 7.76032, 0);
INSERT INTO punti_consegna VALUES (36, 'PC35', 'Chivasso', 'Cintura Est', 45.18952, 7.88668, 0);
INSERT INTO punti_consegna VALUES (37, 'PC36', 'Chieri', 'Cintura Est', 45.00989, 7.82713, 0);
INSERT INTO punti_consegna VALUES (38, 'PC37', 'Pecetto Torinese', 'Cintura Est', 45.02101, 7.74915, 0);

INSERT INTO strade VALUES (1, 4, 8.82, 23.0);
INSERT INTO strade VALUES (1, 32, 9.9, 14.1);
INSERT INTO strade VALUES (1, 33, 10.65, 16.2);
INSERT INTO strade VALUES (1, 34, 3.1, 6.1);
INSERT INTO strade VALUES (1, 35, 4.41, 6.6);
INSERT INTO strade VALUES (1, 36, 16.62, 24.5);
INSERT INTO strade VALUES (2, 3, 3.33, 9.7);
INSERT INTO strade VALUES (2, 5, 1.77, 6.7);
INSERT INTO strade VALUES (2, 6, 1.48, 5.3);
INSERT INTO strade VALUES (2, 11, 1.33, 5.1);
INSERT INTO strade VALUES (3, 6, 1.63, 5.9);
INSERT INTO strade VALUES (3, 7, 2.29, 7.2);
INSERT INTO strade VALUES (3, 8, 2.0, 6.2);
INSERT INTO strade VALUES (3, 9, 3.29, 9.1);
INSERT INTO strade VALUES (3, 10, 2.79, 8.4);
INSERT INTO strade VALUES (4, 5, 4.25, 11.4);
INSERT INTO strade VALUES (4, 7, 3.72, 10.8);
INSERT INTO strade VALUES (4, 9, 1.14, 4.3);
INSERT INTO strade VALUES (4, 10, 4.13, 12.3);
INSERT INTO strade VALUES (4, 35, 6.92, 19.7);
INSERT INTO strade VALUES (5, 6, 3.76, 9.8);
INSERT INTO strade VALUES (5, 9, 3.64, 10.1);
INSERT INTO strade VALUES (5, 11, 0.86, 4.2);
INSERT INTO strade VALUES (5, 27, 6.33, 16.4);
INSERT INTO strade VALUES (6, 8, 3.33, 9.6);
INSERT INTO strade VALUES (6, 11, 2.59, 8.3);
INSERT INTO strade VALUES (7, 8, 2.4, 6.9);
INSERT INTO strade VALUES (7, 9, 3.42, 9.2);
INSERT INTO strade VALUES (7, 10, 0.59, 3.6);
INSERT INTO strade VALUES (7, 38, 8.86, 20.0);
INSERT INTO strade VALUES (8, 10, 2.93, 8.8);
INSERT INTO strade VALUES (8, 12, 6.16, 15.2);
INSERT INTO strade VALUES (9, 10, 3.34, 10.7);
INSERT INTO strade VALUES (9, 11, 4.08, 11.3);
INSERT INTO strade VALUES (9, 35, 7.7, 17.9);
INSERT INTO strade VALUES (10, 38, 7.7, 21.5);
INSERT INTO strade VALUES (11, 27, 6.35, 15.7);
INSERT INTO strade VALUES (12, 13, 4.28, 7.6);
INSERT INTO strade VALUES (12, 14, 7.15, 10.1);
INSERT INTO strade VALUES (12, 15, 10.42, 14.4);
INSERT INTO strade VALUES (12, 37, 13.83, 20.6);
INSERT INTO strade VALUES (12, 38, 7.02, 10.1);
INSERT INTO strade VALUES (13, 14, 9.94, 15.4);
INSERT INTO strade VALUES (13, 15, 6.96, 9.9);
INSERT INTO strade VALUES (13, 16, 6.0, 8.2);
INSERT INTO strade VALUES (13, 17, 24.41, 37.4);
INSERT INTO strade VALUES (13, 21, 7.13, 10.0);
INSERT INTO strade VALUES (14, 17, 19.58, 29.5);
INSERT INTO strade VALUES (14, 37, 10.09, 13.8);
INSERT INTO strade VALUES (14, 38, 4.92, 7.3);
INSERT INTO strade VALUES (15, 16, 4.28, 7.9);
INSERT INTO strade VALUES (15, 17, 15.55, 21.2);
INSERT INTO strade VALUES (15, 21, 12.83, 17.6);
INSERT INTO strade VALUES (16, 17, 21.7, 26.4);
INSERT INTO strade VALUES (16, 21, 10.44, 16.9);
INSERT INTO strade VALUES (16, 22, 9.76, 14.5);
INSERT INTO strade VALUES (16, 23, 16.2, 23.6);
INSERT INTO strade VALUES (18, 19, 1.54, 3.9);
INSERT INTO strade VALUES (18, 20, 6.26, 10.2);
INSERT INTO strade VALUES (18, 21, 7.41, 9.6);
INSERT INTO strade VALUES (18, 24, 6.01, 8.3);
INSERT INTO strade VALUES (18, 25, 4.3, 8.3);
INSERT INTO strade VALUES (18, 28, 8.57, 11.1);
INSERT INTO strade VALUES (19, 20, 7.03, 9.2);
INSERT INTO strade VALUES (19, 21, 6.56, 11.1);
INSERT INTO strade VALUES (19, 22, 9.86, 15.4);
INSERT INTO strade VALUES (19, 24, 6.68, 11.7);
INSERT INTO strade VALUES (19, 25, 5.37, 7.4);
INSERT INTO strade VALUES (20, 22, 9.39, 12.1);
INSERT INTO strade VALUES (20, 23, 13.91, 19.2);
INSERT INTO strade VALUES (20, 24, 2.78, 4.8);
INSERT INTO strade VALUES (20, 25, 4.64, 7.1);
INSERT INTO strade VALUES (20, 26, 11.76, 17.4);
INSERT INTO strade VALUES (21, 22, 6.9, 10.0);
INSERT INTO strade VALUES (21, 23, 14.53, 17.9);
INSERT INTO strade VALUES (22, 23, 7.4, 10.6);
INSERT INTO strade VALUES (23, 26, 15.34, 18.1);
INSERT INTO strade VALUES (24, 25, 2.53, 4.6);
INSERT INTO strade VALUES (24, 26, 12.12, 18.6);
INSERT INTO strade VALUES (25, 26, 16.09, 20.0);
INSERT INTO strade VALUES (25, 28, 5.95, 10.4);
INSERT INTO strade VALUES (27, 28, 5.31, 9.1);
INSERT INTO strade VALUES (27, 29, 5.12, 7.9);
INSERT INTO strade VALUES (27, 30, 7.63, 10.9);
INSERT INTO strade VALUES (28, 29, 8.64, 10.8);
INSERT INTO strade VALUES (28, 31, 13.91, 17.4);
INSERT INTO strade VALUES (29, 30, 3.52, 6.4);
INSERT INTO strade VALUES (29, 31, 13.61, 19.8);
INSERT INTO strade VALUES (29, 32, 7.6, 10.3);
INSERT INTO strade VALUES (30, 31, 8.81, 12.8);
INSERT INTO strade VALUES (30, 32, 7.74, 9.7);
INSERT INTO strade VALUES (31, 32, 12.5, 18.9);
INSERT INTO strade VALUES (32, 33, 6.62, 8.8);
INSERT INTO strade VALUES (32, 34, 9.79, 12.2);
INSERT INTO strade VALUES (32, 36, 17.35, 26.1);
INSERT INTO strade VALUES (33, 34, 9.64, 12.7);
INSERT INTO strade VALUES (33, 36, 11.57, 13.6);
INSERT INTO strade VALUES (34, 35, 6.1, 11.1);
INSERT INTO strade VALUES (34, 36, 14.71, 21.2);
INSERT INTO strade VALUES (35, 37, 15.56, 17.9);
INSERT INTO strade VALUES (37, 38, 7.71, 12.9);

INSERT INTO consegne VALUES (1, 7, '2026-11-02', 'Nutrizione enterale', 1, 9.7);
INSERT INTO consegne VALUES (2, 35, '2026-11-02', 'Set deflussori e siringhe', 2, 4.7);
INSERT INTO consegne VALUES (3, 25, '2026-11-02', 'Nutrizione parenterale', 2, 16.0);
INSERT INTO consegne VALUES (4, 6, '2026-11-02', 'Nutrizione enterale', 1, 7.3);
INSERT INTO consegne VALUES (5, 34, '2026-11-02', 'Set deflussori e siringhe', 2, 3.8);
INSERT INTO consegne VALUES (6, 3, '2026-11-02', 'Integratori orali', 2, 10.7);
INSERT INTO consegne VALUES (7, 14, '2026-11-02', 'Pompa nutrizionale', 1, 3.6);
INSERT INTO consegne VALUES (8, 29, '2026-11-02', 'Pompa nutrizionale', 1, 3.4);
INSERT INTO consegne VALUES (9, 17, '2026-11-02', 'Nutrizione enterale', 3, 24.2);
INSERT INTO consegne VALUES (10, 33, '2026-11-02', 'Nutrizione parenterale', 2, 14.2);
INSERT INTO consegne VALUES (11, 22, '2026-11-02', 'Nutrizione enterale', 4, 35.2);
INSERT INTO consegne VALUES (12, 32, '2026-11-02', 'Integratori orali', 3, 17.7);
INSERT INTO consegne VALUES (13, 13, '2026-11-02', 'Set deflussori e siringhe', 2, 4.6);
INSERT INTO consegne VALUES (14, 10, '2026-11-02', 'Integratori orali', 1, 6.2);
INSERT INTO consegne VALUES (15, 2, '2026-11-02', 'Pompa nutrizionale', 1, 3.4);
INSERT INTO consegne VALUES (16, 26, '2026-11-02', 'Integratori orali', 1, 5.7);
INSERT INTO consegne VALUES (17, 4, '2026-11-02', 'Nutrizione enterale', 1, 8.9);
INSERT INTO consegne VALUES (18, 23, '2026-11-02', 'Integratori orali', 2, 12.5);
INSERT INTO consegne VALUES (19, 9, '2026-11-02', 'Pompa nutrizionale', 1, 3.1);
INSERT INTO consegne VALUES (20, 5, '2026-11-02', 'Nutrizione parenterale', 2, 15.6);
INSERT INTO consegne VALUES (21, 12, '2026-11-02', 'Nutrizione parenterale', 2, 14.2);
INSERT INTO consegne VALUES (22, 37, '2026-11-02', 'Nutrizione enterale', 1, 7.4);
INSERT INTO consegne VALUES (23, 24, '2026-11-02', 'Set deflussori e siringhe', 2, 5.5);
INSERT INTO consegne VALUES (24, 38, '2026-11-02', 'Nutrizione enterale', 2, 16.2);
INSERT INTO consegne VALUES (25, 22, '2026-11-03', 'Integratori orali', 2, 12.0);
INSERT INTO consegne VALUES (26, 24, '2026-11-03', 'Set deflussori e siringhe', 2, 4.5);
INSERT INTO consegne VALUES (27, 6, '2026-11-03', 'Nutrizione enterale', 3, 28.2);
INSERT INTO consegne VALUES (28, 20, '2026-11-03', 'Set deflussori e siringhe', 2, 5.2);
INSERT INTO consegne VALUES (29, 21, '2026-11-03', 'Set deflussori e siringhe', 2, 3.7);
INSERT INTO consegne VALUES (30, 12, '2026-11-03', 'Integratori orali', 2, 11.5);
INSERT INTO consegne VALUES (31, 37, '2026-11-03', 'Integratori orali', 3, 17.7);
INSERT INTO consegne VALUES (32, 32, '2026-11-03', 'Nutrizione enterale', 1, 9.3);
INSERT INTO consegne VALUES (33, 31, '2026-11-03', 'Pompa nutrizionale', 1, 2.3);
INSERT INTO consegne VALUES (34, 38, '2026-11-03', 'Nutrizione enterale', 4, 35.9);
INSERT INTO consegne VALUES (35, 7, '2026-11-03', 'Nutrizione enterale', 3, 26.1);
INSERT INTO consegne VALUES (36, 27, '2026-11-03', 'Nutrizione parenterale', 3, 22.6);
INSERT INTO consegne VALUES (37, 13, '2026-11-03', 'Integratori orali', 1, 5.6);
INSERT INTO consegne VALUES (38, 18, '2026-11-03', 'Pompa nutrizionale', 1, 3.8);
INSERT INTO consegne VALUES (39, 9, '2026-11-03', 'Nutrizione enterale', 3, 28.6);
INSERT INTO consegne VALUES (40, 27, '2026-11-04', 'Nutrizione enterale', 4, 31.2);
INSERT INTO consegne VALUES (41, 21, '2026-11-04', 'Set deflussori e siringhe', 1, 1.3);
INSERT INTO consegne VALUES (42, 31, '2026-11-04', 'Integratori orali', 2, 11.6);
INSERT INTO consegne VALUES (43, 6, '2026-11-04', 'Nutrizione enterale', 1, 8.6);
INSERT INTO consegne VALUES (44, 5, '2026-11-04', 'Nutrizione enterale', 2, 15.8);
INSERT INTO consegne VALUES (45, 12, '2026-11-04', 'Set deflussori e siringhe', 2, 5.0);
INSERT INTO consegne VALUES (46, 16, '2026-11-04', 'Integratori orali', 3, 17.3);
INSERT INTO consegne VALUES (47, 15, '2026-11-04', 'Nutrizione parenterale', 3, 23.1);
INSERT INTO consegne VALUES (48, 17, '2026-11-04', 'Nutrizione enterale', 3, 23.8);
INSERT INTO consegne VALUES (49, 32, '2026-11-04', 'Nutrizione enterale', 3, 25.9);
INSERT INTO consegne VALUES (50, 8, '2026-11-04', 'Set deflussori e siringhe', 2, 3.6);
INSERT INTO consegne VALUES (51, 33, '2026-11-04', 'Integratori orali', 1, 5.8);
INSERT INTO consegne VALUES (52, 37, '2026-11-04', 'Integratori orali', 2, 12.5);
INSERT INTO consegne VALUES (53, 35, '2026-11-04', 'Nutrizione enterale', 1, 9.6);
INSERT INTO consegne VALUES (54, 38, '2026-11-04', 'Integratori orali', 2, 12.1);
INSERT INTO consegne VALUES (55, 24, '2026-11-04', 'Set deflussori e siringhe', 1, 2.9);
INSERT INTO consegne VALUES (56, 13, '2026-11-04', 'Nutrizione enterale', 2, 17.1);
INSERT INTO consegne VALUES (57, 25, '2026-11-05', 'Nutrizione parenterale', 1, 6.3);
INSERT INTO consegne VALUES (58, 23, '2026-11-05', 'Nutrizione parenterale', 3, 24.2);
INSERT INTO consegne VALUES (59, 9, '2026-11-05', 'Integratori orali', 3, 16.4);
INSERT INTO consegne VALUES (60, 28, '2026-11-05', 'Pompa nutrizionale', 1, 2.2);
INSERT INTO consegne VALUES (61, 21, '2026-11-05', 'Nutrizione enterale', 3, 25.6);
INSERT INTO consegne VALUES (62, 3, '2026-11-05', 'Integratori orali', 2, 11.0);
INSERT INTO consegne VALUES (63, 34, '2026-11-05', 'Set deflussori e siringhe', 1, 1.5);
INSERT INTO consegne VALUES (64, 17, '2026-11-05', 'Nutrizione enterale', 4, 37.0);
INSERT INTO consegne VALUES (65, 10, '2026-11-05', 'Nutrizione enterale', 2, 14.4);
INSERT INTO consegne VALUES (66, 22, '2026-11-05', 'Nutrizione parenterale', 3, 24.5);
INSERT INTO consegne VALUES (67, 27, '2026-11-05', 'Integratori orali', 3, 18.3);
INSERT INTO consegne VALUES (68, 26, '2026-11-05', 'Nutrizione enterale', 2, 17.1);
INSERT INTO consegne VALUES (69, 20, '2026-11-05', 'Nutrizione parenterale', 1, 8.1);
INSERT INTO consegne VALUES (70, 35, '2026-11-05', 'Set deflussori e siringhe', 2, 4.7);
INSERT INTO consegne VALUES (71, 35, '2026-11-06', 'Nutrizione enterale', 4, 34.7);
INSERT INTO consegne VALUES (72, 16, '2026-11-06', 'Nutrizione parenterale', 1, 6.9);
INSERT INTO consegne VALUES (73, 37, '2026-11-06', 'Integratori orali', 3, 17.7);
INSERT INTO consegne VALUES (74, 5, '2026-11-06', 'Integratori orali', 3, 16.9);
INSERT INTO consegne VALUES (75, 8, '2026-11-06', 'Nutrizione enterale', 3, 26.6);
INSERT INTO consegne VALUES (76, 28, '2026-11-06', 'Integratori orali', 1, 5.5);
INSERT INTO consegne VALUES (77, 12, '2026-11-06', 'Nutrizione enterale', 2, 18.3);
INSERT INTO consegne VALUES (78, 24, '2026-11-06', 'Nutrizione parenterale', 1, 7.6);
INSERT INTO consegne VALUES (79, 17, '2026-11-06', 'Nutrizione parenterale', 3, 22.0);
INSERT INTO consegne VALUES (80, 38, '2026-11-06', 'Nutrizione enterale', 1, 7.0);
INSERT INTO consegne VALUES (81, 23, '2026-11-06', 'Integratori orali', 2, 10.9);
INSERT INTO consegne VALUES (82, 26, '2026-11-06', 'Set deflussori e siringhe', 1, 2.7);
INSERT INTO consegne VALUES (83, 6, '2026-11-06', 'Integratori orali', 3, 18.8);
INSERT INTO consegne VALUES (84, 2, '2026-11-06', 'Nutrizione enterale', 3, 25.6);
INSERT INTO consegne VALUES (85, 19, '2026-11-06', 'Nutrizione enterale', 1, 9.9);
INSERT INTO consegne VALUES (86, 7, '2026-11-06', 'Nutrizione parenterale', 1, 8.8);
INSERT INTO consegne VALUES (87, 15, '2026-11-06', 'Set deflussori e siringhe', 2, 4.1);
INSERT INTO consegne VALUES (88, 30, '2026-11-06', 'Nutrizione parenterale', 3, 22.1);
INSERT INTO consegne VALUES (89, 21, '2026-11-06', 'Nutrizione enterale', 4, 35.2);
INSERT INTO consegne VALUES (90, 34, '2026-11-06', 'Nutrizione enterale', 4, 36.4);
INSERT INTO consegne VALUES (91, 11, '2026-11-06', 'Set deflussori e siringhe', 2, 4.9);
INSERT INTO consegne VALUES (92, 32, '2026-11-06', 'Nutrizione enterale', 3, 25.6);
INSERT INTO consegne VALUES (93, 27, '2026-11-06', 'Nutrizione enterale', 1, 8.6);
INSERT INTO consegne VALUES (94, 20, '2026-11-06', 'Set deflussori e siringhe', 2, 5.1);
INSERT INTO consegne VALUES (95, 27, '2026-11-09', 'Nutrizione enterale', 2, 17.2);
INSERT INTO consegne VALUES (96, 18, '2026-11-09', 'Nutrizione enterale', 4, 31.7);
INSERT INTO consegne VALUES (97, 2, '2026-11-09', 'Nutrizione parenterale', 1, 8.7);
INSERT INTO consegne VALUES (98, 15, '2026-11-09', 'Nutrizione enterale', 3, 25.6);
INSERT INTO consegne VALUES (99, 6, '2026-11-09', 'Nutrizione parenterale', 1, 8.5);
INSERT INTO consegne VALUES (100, 4, '2026-11-09', 'Integratori orali', 2, 11.7);
INSERT INTO consegne VALUES (101, 35, '2026-11-09', 'Nutrizione parenterale', 3, 20.6);
INSERT INTO consegne VALUES (102, 13, '2026-11-09', 'Integratori orali', 1, 5.0);
INSERT INTO consegne VALUES (103, 24, '2026-11-09', 'Nutrizione enterale', 1, 9.5);
INSERT INTO consegne VALUES (104, 33, '2026-11-09', 'Nutrizione enterale', 3, 23.9);
INSERT INTO consegne VALUES (105, 19, '2026-11-09', 'Nutrizione enterale', 3, 27.3);
INSERT INTO consegne VALUES (106, 3, '2026-11-09', 'Nutrizione enterale', 3, 26.7);
INSERT INTO consegne VALUES (107, 29, '2026-11-09', 'Nutrizione enterale', 2, 18.5);
INSERT INTO consegne VALUES (108, 17, '2026-11-09', 'Integratori orali', 3, 17.1);
INSERT INTO consegne VALUES (109, 35, '2026-11-10', 'Set deflussori e siringhe', 2, 3.9);
INSERT INTO consegne VALUES (110, 22, '2026-11-10', 'Nutrizione enterale', 4, 35.4);
INSERT INTO consegne VALUES (111, 28, '2026-11-10', 'Set deflussori e siringhe', 2, 3.0);
INSERT INTO consegne VALUES (112, 36, '2026-11-10', 'Integratori orali', 3, 18.0);
INSERT INTO consegne VALUES (113, 11, '2026-11-10', 'Set deflussori e siringhe', 2, 3.3);
INSERT INTO consegne VALUES (114, 21, '2026-11-10', 'Integratori orali', 3, 16.8);
INSERT INTO consegne VALUES (115, 14, '2026-11-10', 'Nutrizione enterale', 4, 32.2);
INSERT INTO consegne VALUES (116, 7, '2026-11-10', 'Nutrizione enterale', 1, 7.8);
INSERT INTO consegne VALUES (117, 26, '2026-11-10', 'Integratori orali', 3, 16.7);
INSERT INTO consegne VALUES (118, 19, '2026-11-10', 'Nutrizione parenterale', 2, 14.6);
INSERT INTO consegne VALUES (119, 17, '2026-11-10', 'Integratori orali', 3, 18.7);
INSERT INTO consegne VALUES (120, 9, '2026-11-10', 'Integratori orali', 1, 5.6);
INSERT INTO consegne VALUES (121, 27, '2026-11-10', 'Integratori orali', 1, 6.4);
INSERT INTO consegne VALUES (122, 34, '2026-11-10', 'Nutrizione parenterale', 1, 6.8);
INSERT INTO consegne VALUES (123, 24, '2026-11-10', 'Nutrizione parenterale', 1, 7.0);
INSERT INTO consegne VALUES (124, 6, '2026-11-10', 'Integratori orali', 2, 12.5);
INSERT INTO consegne VALUES (125, 16, '2026-11-10', 'Set deflussori e siringhe', 2, 2.8);
INSERT INTO consegne VALUES (126, 3, '2026-11-10', 'Nutrizione enterale', 1, 9.0);
INSERT INTO consegne VALUES (127, 29, '2026-11-10', 'Set deflussori e siringhe', 2, 2.5);
INSERT INTO consegne VALUES (128, 15, '2026-11-10', 'Integratori orali', 2, 11.5);
INSERT INTO consegne VALUES (129, 36, '2026-11-11', 'Integratori orali', 1, 5.8);
INSERT INTO consegne VALUES (130, 20, '2026-11-11', 'Nutrizione enterale', 1, 7.5);
INSERT INTO consegne VALUES (131, 3, '2026-11-11', 'Pompa nutrizionale', 1, 2.4);
INSERT INTO consegne VALUES (132, 34, '2026-11-11', 'Nutrizione parenterale', 3, 22.8);
INSERT INTO consegne VALUES (133, 29, '2026-11-11', 'Nutrizione parenterale', 3, 21.3);
INSERT INTO consegne VALUES (134, 13, '2026-11-11', 'Nutrizione enterale', 2, 19.7);
INSERT INTO consegne VALUES (135, 5, '2026-11-11', 'Nutrizione parenterale', 2, 14.0);
INSERT INTO consegne VALUES (136, 31, '2026-11-11', 'Integratori orali', 2, 12.6);
INSERT INTO consegne VALUES (137, 32, '2026-11-11', 'Nutrizione enterale', 4, 33.4);
INSERT INTO consegne VALUES (138, 18, '2026-11-11', 'Integratori orali', 2, 11.7);
INSERT INTO consegne VALUES (139, 6, '2026-11-11', 'Nutrizione enterale', 2, 18.2);
INSERT INTO consegne VALUES (140, 9, '2026-11-11', 'Set deflussori e siringhe', 2, 5.2);
INSERT INTO consegne VALUES (141, 8, '2026-11-11', 'Set deflussori e siringhe', 2, 4.3);
INSERT INTO consegne VALUES (142, 21, '2026-11-11', 'Nutrizione enterale', 1, 10.0);
INSERT INTO consegne VALUES (143, 35, '2026-11-11', 'Set deflussori e siringhe', 1, 2.5);
INSERT INTO consegne VALUES (144, 10, '2026-11-11', 'Pompa nutrizionale', 1, 3.3);
INSERT INTO consegne VALUES (145, 33, '2026-11-11', 'Set deflussori e siringhe', 1, 1.1);
INSERT INTO consegne VALUES (146, 23, '2026-11-11', 'Nutrizione enterale', 4, 35.0);
INSERT INTO consegne VALUES (147, 19, '2026-11-12', 'Nutrizione enterale', 4, 34.1);
INSERT INTO consegne VALUES (148, 8, '2026-11-12', 'Nutrizione parenterale', 3, 21.9);
INSERT INTO consegne VALUES (149, 10, '2026-11-12', 'Integratori orali', 1, 6.1);
INSERT INTO consegne VALUES (150, 7, '2026-11-12', 'Nutrizione enterale', 1, 9.4);
INSERT INTO consegne VALUES (151, 13, '2026-11-12', 'Set deflussori e siringhe', 2, 5.5);
INSERT INTO consegne VALUES (152, 29, '2026-11-12', 'Nutrizione enterale', 3, 26.4);
INSERT INTO consegne VALUES (153, 16, '2026-11-12', 'Nutrizione enterale', 1, 9.3);
INSERT INTO consegne VALUES (154, 38, '2026-11-12', 'Nutrizione parenterale', 2, 15.4);
INSERT INTO consegne VALUES (155, 31, '2026-11-12', 'Integratori orali', 1, 5.5);
INSERT INTO consegne VALUES (156, 18, '2026-11-12', 'Integratori orali', 3, 16.8);
INSERT INTO consegne VALUES (157, 15, '2026-11-12', 'Set deflussori e siringhe', 1, 2.4);
INSERT INTO consegne VALUES (158, 5, '2026-11-12', 'Nutrizione enterale', 1, 7.2);
INSERT INTO consegne VALUES (159, 2, '2026-11-12', 'Nutrizione enterale', 3, 23.6);
INSERT INTO consegne VALUES (160, 4, '2026-11-12', 'Set deflussori e siringhe', 1, 1.8);
INSERT INTO consegne VALUES (161, 34, '2026-11-12', 'Integratori orali', 1, 5.4);
INSERT INTO consegne VALUES (162, 30, '2026-11-12', 'Nutrizione parenterale', 2, 13.1);
INSERT INTO consegne VALUES (163, 25, '2026-11-12', 'Pompa nutrizionale', 1, 3.4);
INSERT INTO consegne VALUES (164, 21, '2026-11-12', 'Integratori orali', 2, 12.5);
INSERT INTO consegne VALUES (165, 12, '2026-11-12', 'Integratori orali', 2, 12.2);
INSERT INTO consegne VALUES (166, 38, '2026-11-13', 'Integratori orali', 1, 6.1);
INSERT INTO consegne VALUES (167, 16, '2026-11-13', 'Nutrizione enterale', 1, 8.1);
INSERT INTO consegne VALUES (168, 30, '2026-11-13', 'Nutrizione parenterale', 3, 20.9);
INSERT INTO consegne VALUES (169, 25, '2026-11-13', 'Nutrizione enterale', 4, 35.7);
INSERT INTO consegne VALUES (170, 27, '2026-11-13', 'Nutrizione parenterale', 2, 15.4);
INSERT INTO consegne VALUES (171, 31, '2026-11-13', 'Integratori orali', 2, 12.6);
INSERT INTO consegne VALUES (172, 26, '2026-11-13', 'Integratori orali', 1, 5.2);
INSERT INTO consegne VALUES (173, 23, '2026-11-13', 'Nutrizione enterale', 2, 18.3);
INSERT INTO consegne VALUES (174, 20, '2026-11-13', 'Integratori orali', 3, 17.0);
INSERT INTO consegne VALUES (175, 24, '2026-11-13', 'Nutrizione parenterale', 3, 21.3);
INSERT INTO consegne VALUES (176, 18, '2026-11-13', 'Nutrizione parenterale', 3, 24.2);
INSERT INTO consegne VALUES (177, 6, '2026-11-13', 'Nutrizione enterale', 1, 7.2);
INSERT INTO consegne VALUES (178, 13, '2026-11-13', 'Set deflussori e siringhe', 1, 1.8);
INSERT INTO consegne VALUES (179, 2, '2026-11-13', 'Integratori orali', 3, 18.2);
INSERT INTO consegne VALUES (180, 17, '2026-11-13', 'Nutrizione enterale', 3, 22.0);
INSERT INTO consegne VALUES (181, 5, '2026-11-13', 'Integratori orali', 2, 10.1);
INSERT INTO consegne VALUES (182, 11, '2026-11-13', 'Pompa nutrizionale', 1, 3.5);
INSERT INTO consegne VALUES (183, 15, '2026-11-13', 'Set deflussori e siringhe', 2, 4.0);
INSERT INTO consegne VALUES (184, 4, '2026-11-13', 'Integratori orali', 2, 11.8);
INSERT INTO consegne VALUES (185, 33, '2026-11-13', 'Nutrizione enterale', 2, 18.1);
INSERT INTO consegne VALUES (186, 34, '2026-11-13', 'Integratori orali', 2, 10.7);
INSERT INTO consegne VALUES (187, 32, '2026-11-13', 'Nutrizione enterale', 1, 8.8);
INSERT INTO consegne VALUES (188, 28, '2026-11-13', 'Integratori orali', 2, 11.5);
