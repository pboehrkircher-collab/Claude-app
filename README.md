# Flick Golf

Kleines Golf-Handyspiel für 1–6 Spieler, komplett in einer Datei (`index.html`), läuft im Browser auf Handy und Desktop.

## Spielen
`index.html` im Browser öffnen (oder per GitHub Pages bereitstellen und auf dem Handy „Zum Home-Bildschirm“ hinzufügen).

## Regeln
- 1–6 Spieler. Alle spielen pro Runde dasselbe Loch mit demselben Wind und denselben Böen pro Schlagnummer.
- **Plätze:** Zufallsplatz (Landschaft und 1, 3, 6 oder 9 Löcher wählbar) oder feste Plätze: Möwenklippe (Küste, 9), Eichenpark (Park, 6 oder 9), Tannenschlucht (Wald, 6 oder 9), Oase Dorado (Wüste, 3 oder 9), Grand Tour (alle Landschaften, 9), **Championship** (9 einzigartige, sehr schwere Signature-Löcher: Inselgrün, Seeufer mit Wasser auf ganzer Länge, Fairway-Inseln, 90-Grad-Dogleg mit See, Waldschneise, Halbinsel-Grün, Bunkermeer, Doppel-Dogleg „Schlange“, Klippenfinale am Meer; kleine, schnelle Grüns) und **Atlantis** (6 oder 9 Wasser-Löcher: Trittsteine, Buchten, Kanal, Archipel, Lagune, Mahlstrom, Atoll, Damm, Poseidons Finale – Fairway-Stücke mit Ausbuchtungen und Engstellen, Inseln und Inselgrüns; fast jeder Fehlschlag kostet einen Strafschlag. Jeder volle Schlag ist dort ein hoher, weich landender Ball).
- **GC Eichenried** (nach dem Birdiebook 2018 des GC München Eichenried): A-, B- oder C-Schleife mit je 9 Löchern (Codes `E9-1`, `E9-2`, `E9-3`). Die Löcher sind direkt aus den Lochskizzen des Birdiebooks digitalisiert (2-m-Raster): Fairway, Semirough, Grün, Vorgrün, Bunker, Teiche, Gräben, Baumreihen, Abschläge und Aus-Pfosten liegen wie im Buch, maßstabsgetreu über die Gelb-Länge bis Grünmitte; Herren-Par aus dem Buch. Dargestellt wird der Platz mit geglätteten Umrissen (Fairway mit Mähstreifen, Semirough-Band, Grün, Bunker mit Lippe, Wasser mit Ufer, zusammenhängende Baumkronen); die Spielphysik nutzt unverändert dieselbe Karte. Aus gibt es nur hinter den im Birdiebook eingezeichneten Aus-Pfosten; abseits des Rough liegt tiefes Rough: Dort geht der Ball mit 35 % verloren (Strafschlag, nochmal von der alten Stelle). Gefundene Bälle fliegen aus dem tiefen Rough deutlich kürzer und streuen stark.
- **Platz-Code:** Jeder Platz hat einen Code (z. B. `K9-48213` = Küste, 9 Löcher, Nummer 48213). Er steht beim Lochstart und im Endstand; im Startmenü unter „Platz-Code eingeben“ spielt man genau denselben Platz nach.
- **Landschaften:** Park (breite Fairways, Teiche), Küste (Meer an einer Seite = Wasser, Strand davor, Dünen, viel Wind), Wald (enge Fairways, viele Bäume und Doglegs, wenig Wind), Wüste (Sand statt Rough, Kakteen, Oasen mit Palmen), Mix.
- **Spielform:** Zählspiel (wenigste Schläge gewinnt) oder Lochwettspiel (wer ein Loch allein mit den wenigsten Schlägen spielt, bekommt einen Punkt; Gleichstand = geteilt).
- **Loch-Besonderheiten** (auf allen normalen Plätzen, pro Platz gemischt, 1–2 pro Loch): einzelner Baum im Fairway, Bunkerreihe quer, schräger Bach, schmales oder breites Fairway, Inselgrün (Par 3), winziges oder riesiges Grün, Topfbunker, geteiltes Fairway mit Teich, langes Sandfeld, Wasser hinter dem Grün, Baumallee, schnelles Grün. Der Lochstart nennt sie.
- Par 3, 4 und 5 gemischt (165–510 m), Par 4/5 oft mit Dogleg (Par 5 auch doppelt); hohe Bäume an der Innenkurve, die Ziellinie zeigt automatisch um die Ecke.
- Jeder spielt das Loch, bis er eingelocht hat (höchstens 10 Schläge), dann ist der Nächste dran. Die Reihenfolge bleibt auf jedem Loch gleich.
- **Stechen:** Steht es am Ende für Platz 1 gleich (Zählspiel: Schläge, Lochwettspiel: Punkte), spielen nur die Gleichplatzierten ein Zusatzloch. Wer weniger Schläge braucht, gewinnt; bei erneutem Gleichstand folgt das nächste Stechen-Loch.
- Liegt direkt vor der Fahne Wasser, wählt das Spiel einen hohen Schläger (Wedge/„Hohes Eisen“), der steil landet und kaum rollt. Die Ziellinie wählt automatisch einen Punkt, den man ohne Aus und hohe Bäume erreicht.
- **Schlagen:** Finger gedrückt halten, die Energieleiste lädt auf und wieder ab (Markierung ≈ nötige Kraft, ohne Wind). Zum Zielen den Finger nach links/rechts schieben, loslassen = Schlag. Der Schläger (Driver, Eisen, Wedge, Putter) wird automatisch gewählt.
- **Effet:** während der Ball fliegt einmal wischen – seitlich = Kurve, nach unten = Backspin, nach oben = Topspin.
- **Grün:** Jedes Grün hat ein Gefälle (wandernde Pfeile), Putts laufen entsprechend ab. Rund ums Grün liegt ein Vorgrün, von dort wird auch geputtet.
- **Lagen:** Aus Rough, Wüstensand, Strand und Bunker fliegt der Ball kürzer und wird manchmal unsauber getroffen (weniger Kraft, Richtung streut).
- **Ganzes Loch:** Lupen-Knopf rechts oben unter der Scorecard zeigt das komplette Loch, nochmal tippen (oder auf den Platz tippen) bringt die Ansicht zurück zum Ball.
- **Wind:** Anzeige oben, Pfeil am Ball, wehende Fahne und Windstreifen.
- **Wasser:** 1 Strafschlag, Drop dort, wo der Ball ins Wasser ging (auf der Linie zurück zur Abschlagstelle, nicht näher zur Fahne). **Aus und verlorener Ball:** 1 Strafschlag, nochmal von der alten Stelle.
- **Zielfernrohr (für alle):** Beim Aufladen zeigt ein Kreuz, wo der Ball landet (mit Wind), ein Punkt, wo er liegen bleibt. Rot = endet im Wasser oder Aus.
- **Pro-Shop:** Nach jedem Loch außer dem letzten kauft jeder mit Spielmünzen Upgrades: Kraftpaket (+20 % Weite), Windschutz (Wind nur 30 %), Riesen-Loch (3× so groß), Flitschball (springt einmal übers Wasser), Magnetball, Ruhige Hand, Soft-Ball, Freischlag. Kein echtes Geld.
- Die automatische Schlägerwahl rechnet Gegen- und Rückenwind ein; Wedge und hohes Eisen stoppen nach der Landung schnell.
