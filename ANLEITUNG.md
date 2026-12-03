# Rechnerei: Was du einmalig tun musst (ca. 45 Minuten)

Alles andere übernimmt Claude. Diese Schritte gehen nur mit deiner Person, deinem Ausweis oder deinem Konto.

## 1. Impressum-Daten (2 Min.)

Eine deutsche Website braucht ein Impressum mit echtem Namen und einer ladungsfähigen Anschrift. Schick Claude deinen Namen, deine Adresse und eine Kontakt-E-Mail, oder trag sie selbst in `config.py` bei `OPERATOR` ein.

> Tipp: Wenn du deine Privatadresse nicht veröffentlichen willst, gibt es Impressum-Adressdienste (ca. 5–10 €/Monat). Das ist eine Ausgabe für Stufe 1, jetzt geht es auch mit deiner eigenen Adresse.

## 2. Website online stellen (10 Min.)

Das Repository ist im Moment **privat**. GitHub Pages ist kostenlos nur für öffentliche Repositories verfügbar.

1. *(Empfohlen)* Repository umbenennen in `rechnerei`: **Settings → General → Repository name**. Dann lautet die Adresse `https://anthonycontent.github.io/rechnerei/`, statt `…/claude-code/`.
2. Repository öffentlich machen: **Settings → General → Danger Zone → Change visibility → Public**. Im Repository liegt nur der Code der Website und keine geheimen Daten.
3. **Settings → Pages → Build and deployment**: Source „Deploy from a branch“, Branch `claude/online-business-idea-3yw69b`, Ordner `/docs` → **Save**.
4. Nach 1–2 Minuten ist die Seite online. Sag Claude die Adresse, dann wird `BASE_URL` in `config.py` angepasst.

## 3. Produkt bei Gumroad einstellen (15 Min.)

Gumroad ist kostenlos und nimmt nur eine Gebühr pro Verkauf. Gumroad tritt dabei selbst als Verkäufer auf und kümmert sich um die Umsatzsteuer gegenüber den Käufern. Das ist für den Anfang die einfachste Lösung.

1. Konto anlegen auf gumroad.com und Auszahlungskonto (IBAN) hinterlegen.
2. **New product → Digital product**.
3. Texte aus `products/listing/gumroad-listing.md` einfügen.
4. Datei hochladen: `products/dist/Selbststaendigen-Starterpaket.xlsx`.
5. Titelbild hochladen: `products/listing/cover.png`.
6. Veröffentlichen und **den Produktlink an Claude schicken**. Claude trägt ihn dann auf allen Seiten ein.

## 4. Google Search Console (10 Min.)

So weiß Google, dass es die Seite gibt, und wir sehen später, über welche Suchbegriffe die Besucher kommen.

1. search.google.com/search-console → **Property hinzufügen** → URL-Präfix → die Adresse der Website.
2. Als Bestätigungsmethode „HTML-Datei“ wählen und den Dateinamen (z. B. `google1234abcd.html`) an Claude schicken. Claude legt die Datei an.
3. Danach unter **Sitemaps** `sitemap.xml` einreichen.

## 5. Später, sobald regelmäßig verkauft wird

- **Gewerbe anmelden** (ca. 20–60 €, je nach Stadt) und den Fragebogen zur steuerlichen Erfassung bei ELSTER ausfüllen. Kleinunternehmerregelung wählen.
- **Eigene Domain** (ca. 10 €/Jahr), z. B. `rechnerei.de`. Das ist die erste Reinvestition laut Plan.

---

## Reinvestitionsplan bis 8.000 €/Monat

| Stufe | Umsatz/Monat | Reinvestition |
|---|---|---|
| 0 | 0 € | Alles kostenlos (GitHub Pages, Gumroad) |
| 1 | erste ~50 € | Gewerbe, eigene Domain |
| 2 | 100–300 € | Etsy-Shop für die Vorlagen, weitere Produkte |
| 3 | 300–1.000 € | Werbung (Pinterest/Google, 5 €/Tag) nur für Bestseller, sofort stoppen, wenn kein Gewinn |
| 4 | 1.000–3.000 € | Premium-Web-App im Abo (9–19 €/Monat), z. B. mit E-Rechnungs-Export (ZUGFeRD) |
| 5 | 3.000–8.000 € | Werbung für das Abo skalieren, Kooperationen mit Steuerberatern und Innungen |
