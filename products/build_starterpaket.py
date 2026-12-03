#!/usr/bin/env python3
"""Generates the paid product: Selbststaendigen-Starterpaket.xlsx

Works in Excel, LibreOffice and Google Sheets (only classic functions:
SUMIFS, SUMPRODUCT, IF, DATE, TODAY, ROUND, MIN, MAX).

Usage: python3 products/build_starterpaket.py
"""
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).parent / "dist" / "Selbststaendigen-Starterpaket.xlsx"

GREEN = "1F6F4A"
SOFT = "E6F2EC"
INPUT = "FFF8E1"
GREY = "F2F0EA"
EUR = '#,##0.00 "€"'
PCT = "0%"
DATE = "DD.MM.YYYY"

H1 = Font(size=18, bold=True, color=GREEN)
H2 = Font(size=13, bold=True)
BOLD = Font(bold=True)
WHITE_BOLD = Font(bold=True, color="FFFFFF")
MUTED = Font(color="5D625A", italic=True)
FILL_HEAD = PatternFill("solid", fgColor=GREEN)
FILL_INPUT = PatternFill("solid", fgColor=INPUT)
FILL_SOFT = PatternFill("solid", fgColor=SOFT)
FILL_GREY = PatternFill("solid", fgColor=GREY)
THIN = Side(style="thin", color="CCCCCC")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

ROWS = 300  # rows prepared in the Einnahmen/Ausgaben tables


def header_row(ws, row, labels, widths=None):
    for i, label in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=label)
        c.font = WHITE_BOLD
        c.fill = FILL_HEAD
        c.alignment = Alignment(vertical="center", wrap_text=True)
    if widths:
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[chr(64 + i)].width = w
    ws.row_dimensions[row].height = 30


def input_cell(ws, ref, value=None, fmt=None):
    c = ws[ref]
    if value is not None:
        c.value = value
    c.fill = FILL_INPUT
    c.border = BOX
    if fmt:
        c.number_format = fmt
    return c


def label(ws, ref, text, font=None):
    c = ws[ref]
    c.value = text
    if font:
        c.font = font
    return c


# --------------------------------------------------------------------------
wb = Workbook()

# 1) Start ------------------------------------------------------------------
ws = wb.active
ws.title = "Start"
ws.column_dimensions["A"].width = 34
ws.column_dimensions["B"].width = 46
ws.column_dimensions["C"].width = 50
label(ws, "A1", "Selbstständigen-Starterpaket", H1)
label(ws, "A2", "Gelbe Felder sind Eingabefelder. Alle anderen Werte werden automatisch berechnet.", MUTED)

label(ws, "A4", "1. Deine Stammdaten", H2)
stamm = [
    ("Name / Firma", "Max Mustermann"),
    ("Straße und Hausnummer", "Musterstraße 1"),
    ("PLZ und Ort", "12345 Musterstadt"),
    ("Telefon / E-Mail", "info@beispiel.de"),
    ("Steuernummer oder USt-IdNr.", "12/345/67890"),
    ("IBAN", "DE00 0000 0000 0000 0000 00"),
    ("Bank", "Musterbank"),
    ("Kleinunternehmer (§ 19 UStG)?", "Ja"),
    ("Geschäftsjahr", 2026),
    ("Steuersatz für Rücklage (%)", 0.25),
    ("Umsatz im Vorjahr (€)", 0),
]
for i, (k, v) in enumerate(stamm):
    r = 5 + i
    label(ws, f"A{r}", k)
    input_cell(ws, f"B{r}", v)
ws["B14"].number_format = PCT
ws["B15"].number_format = EUR
dv_yn = DataValidation(type="list", formula1='"Ja,Nein"', allow_blank=False)
ws.add_data_validation(dv_yn)
dv_yn.add("B12")
label(ws, "C12", "Ja = keine Umsatzsteuer auf Rechnungen", MUTED)
label(ws, "C14", "Anteil deines Gewinns, den du für Steuern zurücklegst. 25 % ist eine vorsichtige Annahme.", MUTED)
ws["C14"].alignment = WRAP

label(ws, "A18", "2. So benutzt du die Datei", H2)
steps = [
    ("Rechnung", "Kundendaten und Positionen eintragen, Rechnungsnummer erhöhen, als PDF exportieren (Datei → Drucken → Als PDF speichern)."),
    ("Einnahmen", "Jede geschriebene Rechnung hier eintragen. Sobald das Geld da ist, das Datum bei „Bezahlt am“ eintragen. Offene und überfällige Rechnungen werden markiert."),
    ("Ausgaben", "Jeden Beleg (Software, Material, Telefon …) mit Datum, Betrag und Kategorie eintragen."),
    ("EÜR", "Deine Einnahmen-Überschuss-Rechnung: Gewinn pro Monat und fürs Jahr, automatisch aus Einnahmen und Ausgaben."),
    ("Steuer-Rücklage", "Zeigt dir jederzeit, wie viel Geld du für Einkommensteuer und Umsatzsteuer auf die Seite legen solltest."),
    ("KU-Ampel", "Warnt dich, bevor du die Kleinunternehmergrenzen von 25.000 € bzw. 100.000 € überschreitest."),
    ("Stundensatz", "Berechnet, welchen Stundensatz du mindestens verlangen musst."),
]
for i, (k, v) in enumerate(steps):
    r = 19 + i
    label(ws, f"A{r}", k, BOLD)
    c = label(ws, f"B{r}", v)
    ws.merge_cells(f"B{r}:C{r}")
    c.alignment = WRAP
    ws.row_dimensions[r].height = 32

label(ws, "A27", "Hinweis", BOLD)
c = label(ws, "B27", "Diese Vorlage hilft dir bei der Organisation. Sie ersetzt keine Steuerberatung. Rechtsstand: Dezember 2026.")
ws.merge_cells("B27:C27")
c.alignment = WRAP
c.font = MUTED

S_NAME, S_STREET, S_CITY, S_CONTACT, S_TAX, S_IBAN, S_BANK = (f"Start!$B${r}" for r in range(5, 12))
KU = "Start!$B$12"
JAHR = "Start!$B$13"
RATE = "Start!$B$14"
VORJAHR = "Start!$B$15"

# 2) Rechnung ---------------------------------------------------------------
ws = wb.create_sheet("Rechnung")
widths = {"A": 6, "B": 44, "C": 10, "D": 10, "E": 15, "F": 16}
for col, w in widths.items():
    ws.column_dimensions[col].width = w
ws["A1"] = f"={S_NAME}&\" · \"&{S_STREET}&\" · \"&{S_CITY}"
ws["A1"].font = Font(size=8, underline="single")
ws["E1"] = f"={S_NAME}"
ws["E1"].font = BOLD
ws["E2"] = f"={S_STREET}"
ws["E3"] = f"={S_CITY}"
ws["E4"] = f"={S_CONTACT}"
for r in range(1, 5):
    ws[f"E{r}"].alignment = Alignment(horizontal="right")
    ws.merge_cells(f"E{r}:F{r}")

label(ws, "A3", "Empfänger:", MUTED)
for r in (4, 5, 6):
    input_cell(ws, f"A{r}")
    ws.merge_cells(f"A{r}:C{r}")
ws["A4"].value = "Erika Musterfrau"
ws["A5"].value = "Beispielweg 5"
ws["A6"].value = "54321 Beispielstadt"

for r, (k, v, fmt) in enumerate(
    [("Rechnungsnummer:", "2026-001", None), ("Rechnungsdatum:", date.today(), DATE), ("Leistungsdatum:", "", None), ("Zahlungsziel (Tage):", 14, None)],
    start=8,
):
    label(ws, f"D{r}", k)
    ws[f"D{r}"].alignment = Alignment(horizontal="right")
    input_cell(ws, f"E{r}", v, fmt)
    ws.merge_cells(f"E{r}:F{r}")
ws["E9"].alignment = Alignment(horizontal="left")

label(ws, "A12", "Rechnung", Font(size=18, bold=True))
header_row(ws, 14, ["Pos.", "Beschreibung", "Menge", "Einheit", "Einzelpreis", "Gesamt"])
for col, w in widths.items():
    ws.column_dimensions[col].width = w
for i in range(10):
    r = 15 + i
    ws[f"A{r}"] = f'=IF(B{r}="","",{i + 1})'
    input_cell(ws, f"B{r}")
    input_cell(ws, f"C{r}")
    input_cell(ws, f"D{r}")
    input_cell(ws, f"E{r}", fmt=EUR)
    ws[f"F{r}"] = f'=IF(B{r}="","",ROUND(C{r}*E{r},2))'
    ws[f"F{r}"].number_format = EUR
ws["B15"].value = "Beratung"
ws["C15"].value = 4
ws["D15"].value = "Std."
ws["E15"].value = 75

label(ws, "E26", "Summe netto")
ws["F26"] = "=SUM(F15:F24)"
label(ws, "E27", "USt.-Satz")
input_cell(ws, "F27", 0.19, PCT)
ws["E28"] = f'=IF({KU}="Ja","","zzgl. Umsatzsteuer")'
ws["F28"] = f'=IF({KU}="Ja",0,ROUND(F26*F27,2))'
label(ws, "E29", "Gesamtbetrag", BOLD)
ws["F29"] = "=F26+F28"
ws["F29"].font = BOLD
for r in (26, 28, 29):
    ws[f"F{r}"].number_format = EUR
ws["E29"].border = Border(top=Side(style="medium"))
ws["F29"].border = Border(top=Side(style="medium"))

ws["A31"] = f'=IF({KU}="Ja","Gemäß § 19 UStG wird keine Umsatzsteuer berechnet.","")'
ws["A32"] = "Bitte überweisen Sie den Gesamtbetrag unter Angabe der Rechnungsnummer bis zum:"
ws["E32"] = '=IF(E9="","",E9+E11)'
ws["E32"].number_format = DATE
ws["E32"].font = BOLD
ws["A34"] = f'={S_NAME}&" · "&{S_STREET}&" · "&{S_CITY}'
ws["A35"] = f'="Steuernummer/USt-IdNr.: "&{S_TAX}&" · IBAN: "&{S_IBAN}&" · Bank: "&{S_BANK}'
for r in (34, 35):
    ws[f"A{r}"].font = Font(size=8, color="555555")
ws.print_area = "A1:F35"
ws.page_setup.paperSize = ws.PAPERSIZE_A4
ws.page_setup.fitToWidth = 1
ws.sheet_properties.pageSetUpPr.fitToPage = True

# 3) Einnahmen --------------------------------------------------------------
ws = wb.create_sheet("Einnahmen")
header_row(
    ws, 1,
    ["Rechnungsdatum", "Rechnungsnr.", "Kunde", "Betrag netto", "USt.-Satz", "USt.", "Brutto", "Fällig am", "Bezahlt am", "Status"],
    [15, 14, 28, 14, 10, 12, 14, 13, 13, 13],
)
dv_rate = DataValidation(type="list", formula1='"0%,7%,19%"', allow_blank=True)
ws.add_data_validation(dv_rate)
for r in range(2, ROWS + 2):
    for col in "ABCDEI":
        input_cell(ws, f"{col}{r}")
    ws[f"A{r}"].number_format = DATE
    ws[f"I{r}"].number_format = DATE
    ws[f"D{r}"].number_format = EUR
    ws[f"E{r}"].number_format = PCT
    ws[f"F{r}"] = f'=IF(D{r}="","",ROUND(D{r}*E{r},2))'
    ws[f"G{r}"] = f'=IF(D{r}="","",D{r}+F{r})'
    ws[f"H{r}"] = f'=IF(A{r}="","",A{r}+14)'
    ws[f"J{r}"] = f'=IF(D{r}="","",IF(I{r}<>"","bezahlt",IF(TODAY()>H{r},"überfällig","offen")))'
    for col in "FG":
        ws[f"{col}{r}"].number_format = EUR
    ws[f"H{r}"].number_format = DATE
dv_rate.add(f"E2:E{ROWS + 1}")
ws.freeze_panes = "A2"
rng = f"J2:J{ROWS + 1}"
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"überfällig"'], fill=PatternFill("solid", fgColor="F8D7CF"), font=Font(color="A33A1F", bold=True)))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"offen"'], fill=PatternFill("solid", fgColor="FDF3DC")))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"bezahlt"'], fill=FILL_SOFT))
# example row
ws["A2"].value = "=DATE(Start!B13,1,15)"
ws["B2"].value = "2026-001"
ws["C2"].value = "Beispielkunde (Zeile löschen)"
ws["D2"].value = 300
ws["E2"].value = 0
ws["I2"].value = "=A2+10"

# 4) Ausgaben ---------------------------------------------------------------
ws = wb.create_sheet("Ausgaben")
cats = ["Material/Waren", "Software & Abos", "Telefon & Internet", "Büro & Miete", "Fahrzeug & Reise", "Werbung", "Weiterbildung", "Versicherungen (betrieblich)", "Fremdleistungen", "Sonstiges"]
header_row(
    ws, 1,
    ["Datum", "Beleg-Nr.", "Lieferant / Zweck", "Kategorie", "Betrag netto", "USt.-Satz", "Vorsteuer", "Brutto"],
    [13, 12, 32, 26, 14, 10, 12, 14],
)
dv_cat = DataValidation(type="list", formula1='"' + ",".join(cats) + '"', allow_blank=True)
dv_rate2 = DataValidation(type="list", formula1='"0%,7%,19%"', allow_blank=True)
ws.add_data_validation(dv_cat)
ws.add_data_validation(dv_rate2)
for r in range(2, ROWS + 2):
    for col in "ABCDEF":
        input_cell(ws, f"{col}{r}")
    ws[f"A{r}"].number_format = DATE
    ws[f"E{r}"].number_format = EUR
    ws[f"F{r}"].number_format = PCT
    ws[f"G{r}"] = f'=IF(E{r}="","",ROUND(E{r}*F{r},2))'
    ws[f"H{r}"] = f'=IF(E{r}="","",E{r}+G{r})'
    ws[f"G{r}"].number_format = EUR
    ws[f"H{r}"].number_format = EUR
dv_cat.add(f"D2:D{ROWS + 1}")
dv_rate2.add(f"F2:F{ROWS + 1}")
ws.freeze_panes = "A2"
label(ws, "J1", "Als Kleinunternehmer: Bruttobetrag bei „Betrag netto“ eintragen und USt.-Satz 0 % wählen, weil du keine Vorsteuer zurückbekommst.", MUTED)
ws["A2"].value = "=DATE(Start!B13,1,20)"
ws["C2"].value = "Beispiel: Software (Zeile löschen)"
ws["D2"].value = "Software & Abos"
ws["E2"].value = 29.99
ws["F2"].value = 0

E_END = ROWS + 1
EIN_D, EIN_A, EIN_F = f"Einnahmen!$D$2:$D${E_END}", f"Einnahmen!$A$2:$A${E_END}", f"Einnahmen!$F$2:$F${E_END}"
AUS_E, AUS_A, AUS_G, AUS_D = f"Ausgaben!$E$2:$E${E_END}", f"Ausgaben!$A$2:$A${E_END}", f"Ausgaben!$G$2:$G${E_END}", f"Ausgaben!$D$2:$D${E_END}"


def month_sum(values, dates, m):
    return f'SUMIFS({values},{dates},">="&DATE({JAHR},{m},1),{dates},"<"&DATE({JAHR},{m + 1},1))'


# 5) EÜR --------------------------------------------------------------------
ws = wb.create_sheet("EÜR")
label(ws, "A1", "Einnahmen-Überschuss-Rechnung", H1)
ws["A2"] = f'="Geschäftsjahr "&{JAHR}'
ws["A2"].font = MUTED
header_row(ws, 4, ["Monat", "Einnahmen netto", "Ausgaben netto", "Gewinn", "USt. eingenommen", "Vorsteuer", "USt.-Zahllast"], [14, 17, 17, 15, 18, 13, 15])
months = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
for i, m in enumerate(months, start=1):
    r = 4 + i
    ws[f"A{r}"] = m
    ws[f"B{r}"] = "=" + month_sum(EIN_D, EIN_A, i)
    ws[f"C{r}"] = "=" + month_sum(AUS_E, AUS_A, i)
    ws[f"D{r}"] = f"=B{r}-C{r}"
    ws[f"E{r}"] = "=" + month_sum(EIN_F, EIN_A, i)
    ws[f"F{r}"] = "=" + month_sum(AUS_G, AUS_A, i)
    ws[f"G{r}"] = f"=E{r}-F{r}"
    for col in "BCDEFG":
        ws[f"{col}{r}"].number_format = EUR
    if i % 2 == 0:
        for col in "ABCDEFG":
            ws[f"{col}{r}"].fill = FILL_GREY
ws["A17"] = "Summe"
ws["A17"].font = BOLD
for col in "BCDEFG":
    ws[f"{col}17"] = f"=SUM({col}5:{col}16)"
    ws[f"{col}17"].number_format = EUR
    ws[f"{col}17"].font = BOLD
    ws[f"{col}17"].border = Border(top=Side(style="medium"))
ws.conditional_formatting.add("D5:D17", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="A33A1F")))

label(ws, "A20", "Ausgaben nach Kategorie", H2)
for i, cat in enumerate(cats):
    r = 21 + i
    ws[f"A{r}"] = cat
    ws[f"B{r}"] = f'=SUMIFS({AUS_E},{AUS_D},A{r},{AUS_A},">="&DATE({JAHR},1,1),{AUS_A},"<"&DATE({JAHR}+1,1,1))'
    ws[f"B{r}"].number_format = EUR
ws.column_dimensions["A"].width = 28

# 6) Steuer-Rücklage --------------------------------------------------------
ws = wb.create_sheet("Steuer-Rücklage")
ws.column_dimensions["A"].width = 46
ws.column_dimensions["B"].width = 18
ws.column_dimensions["C"].width = 60
label(ws, "A1", "Steuer-Rücklage", H1)
label(ws, "A2", "So viel Geld gehört nicht dir, sondern bald dem Finanzamt. Am besten auf ein separates Konto legen.", MUTED)
rows = [
    ("Gewinn bisher (aus EÜR)", "=EÜR!D17", "Einnahmen minus Ausgaben im Geschäftsjahr"),
    ("Rücklage-Satz Einkommensteuer", f"={RATE}", "Einstellbar auf dem Blatt „Start“"),
    ("Rücklage Einkommensteuer", "=MAX(0,ROUND(B4*B5,2))", "Vorsichtige Schätzung, keine exakte Steuerberechnung"),
    ("Umsatzsteuer-Zahllast (noch abzuführen)", f'=IF({KU}="Ja",0,MAX(0,EÜR!G17))', "Eingenommene USt. minus Vorsteuer; bereits gezahlte Vorauszahlungen abziehen"),
    ("Bereits an das Finanzamt gezahlt", None, "Vorauszahlungen und USt.-Voranmeldungen dieses Jahres"),
    ("Jetzt zurücklegen", "=MAX(0,B6+B7-B8)", ""),
]
for i, (k, f, note) in enumerate(rows):
    r = 4 + i
    label(ws, f"A{r}", k)
    if f is None:
        input_cell(ws, f"B{r}", 0, EUR)
    else:
        ws[f"B{r}"] = f
        ws[f"B{r}"].number_format = EUR
    label(ws, f"C{r}", note, MUTED)
ws["B5"].number_format = PCT
ws["A9"].font = Font(size=14, bold=True)
ws["B9"].font = Font(size=14, bold=True, color=GREEN)
ws["B9"].fill = FILL_SOFT

# 7) KU-Ampel ---------------------------------------------------------------
ws = wb.create_sheet("KU-Ampel")
ws.column_dimensions["A"].width = 40
ws.column_dimensions["B"].width = 18
ws.column_dimensions["C"].width = 70
label(ws, "A1", "Kleinunternehmer-Ampel", H1)
label(ws, "A2", "Grenzen seit 2025: Vorjahr max. 25.000 €, laufendes Jahr max. 100.000 €. Im Gründungsjahr max. 25.000 €.", MUTED)
label(ws, "A4", "Umsatz im Vorjahr")
ws["B4"] = f"={VORJAHR}"
label(ws, "A5", "Umsatz bisher im Geschäftsjahr")
ws["B5"] = "=EÜR!B17+EÜR!E17"
label(ws, "A6", "Gründungsjahr?")
input_cell(ws, "B6", "Nein")
dv_yn2 = DataValidation(type="list", formula1='"Ja,Nein"', allow_blank=False)
ws.add_data_validation(dv_yn2)
dv_yn2.add("B6")
label(ws, "A7", "Grenze im laufenden Jahr")
ws["B7"] = '=IF(B6="Ja",25000,100000)'
label(ws, "A8", "Noch Luft bis zur Grenze")
ws["B8"] = "=MAX(0,B7-B5)"
label(ws, "A9", "Ausgeschöpft")
ws["B9"] = "=IF(B7=0,0,B5/B7)"
ws["B9"].number_format = PCT
for r in (4, 5, 7, 8):
    ws[f"B{r}"].number_format = EUR
label(ws, "A11", "Status", Font(size=14, bold=True))
ws["B11"] = '=IF(AND(B6="Nein",B4>25000),"ROT",IF(B5>B7,"ROT",IF(B9>=0.8,"GELB","GRÜN")))'
ws["B11"].font = Font(size=14, bold=True)
ws["C11"] = (
    '=IF(AND(B6="Nein",B4>25000),"Vorjahresumsatz über 25.000 €: Du bist dieses Jahr kein Kleinunternehmer.",'
    'IF(B5>B7,"Grenze überschritten: Die Regelung endet mit dem Umsatz, der die Grenze überschreitet. Steuerberater fragen!",'
    'IF(B9>=0.8,"Achtung, du näherst dich der Grenze.","Alles im grünen Bereich.")))'
)
ws["C11"].alignment = WRAP
ws["A13"] = "Ausblick Folgejahr"
ws["A13"].font = BOLD
ws["C13"] = '=IF(B5>25000,"Umsatz über 25.000 €: Im nächsten Jahr bist du kein Kleinunternehmer mehr.","Bleibst du bei max. 25.000 €, kannst du nächstes Jahr Kleinunternehmer bleiben.")'
ws["C13"].alignment = WRAP
ws.conditional_formatting.add("B11", CellIsRule(operator="equal", formula=['"ROT"'], fill=PatternFill("solid", fgColor="F8D7CF")))
ws.conditional_formatting.add("B11", CellIsRule(operator="equal", formula=['"GELB"'], fill=PatternFill("solid", fgColor="FDF3DC")))
ws.conditional_formatting.add("B11", CellIsRule(operator="equal", formula=['"GRÜN"'], fill=FILL_SOFT))
label(ws, "A15", "Hinweis: Als Kleinunternehmer ist dein Umsatz die Summe deiner Einnahmen (Spalte „Betrag netto“ mit 0 % USt.).", MUTED)

# 8) Stundensatz ------------------------------------------------------------
ws = wb.create_sheet("Stundensatz")
ws.column_dimensions["A"].width = 44
ws.column_dimensions["B"].width = 16
ws.column_dimensions["C"].width = 50
label(ws, "A1", "Stundensatz-Kalkulator", H1)
inputs = [
    ("Wunsch-Netto pro Monat (privat)", 3000, EUR, "Was du zum Leben ausgeben willst"),
    ("Betriebskosten pro Monat", 400, EUR, "Software, Büro, Auto, Telefon …"),
    ("Kranken- & Rentenversicherung pro Monat", 750, EUR, ""),
    ("Steuersatz auf den Gewinn", 0.25, PCT, "Vorsichtige Schätzung"),
    ("Urlaubstage pro Jahr", 25, None, ""),
    ("Krankheitstage pro Jahr", 10, None, ""),
    ("Feiertage an Werktagen", 10, None, ""),
    ("Arbeitsstunden pro Tag", 8, None, ""),
    ("Davon abrechenbar", 0.65, PCT, "Rest: Akquise, Buchhaltung, Leerlauf"),
]
for i, (k, v, fmt, note) in enumerate(inputs):
    r = 3 + i
    label(ws, f"A{r}", k)
    input_cell(ws, f"B{r}", v, fmt)
    label(ws, f"C{r}", note, MUTED)
results = [
    ("Benötigter Gewinn vor Steuern (Jahr)", "=B3*12/(1-B6)+B5*12", EUR),
    ("Benötigter Umsatz (Jahr, netto)", "=B13+B4*12", EUR),
    ("Arbeitstage pro Jahr", "=260-B7-B8-B9", "0"),
    ("Abrechenbare Stunden pro Jahr", "=ROUND(B15*B10*B11,0)", "0"),
    ("Mindest-Stundensatz (netto)", "=IF(B16>0,B14/B16,0)", EUR),
    ("Stundensatz inkl. 19 % USt.", "=B17*1.19", EUR),
    ("Tagessatz (netto)", "=B17*B10", EUR),
]
for i, (k, f, fmt) in enumerate(results):
    r = 13 + i
    label(ws, f"A{r}", k)
    ws[f"B{r}"] = f
    ws[f"B{r}"].number_format = fmt
ws["A17"].font = Font(size=14, bold=True)
ws["B17"].font = Font(size=14, bold=True, color=GREEN)
ws["B17"].fill = FILL_SOFT

for sheet in wb.worksheets:
    sheet.sheet_view.showGridLines = sheet.title in ("Einnahmen", "Ausgaben")

OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print("Wrote", OUT)
