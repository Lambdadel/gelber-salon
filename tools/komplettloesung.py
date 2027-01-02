# Komplettlösung „Der Gelbe Salon“ als PDF – bei jeder Spieländerung mit aktualisieren
# Aufruf: python3 tools/komplettloesung.py  ->  adventure/Komplettloesung.pdf
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import CondPageBreak
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os, datetime
F='/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
if not os.path.isdir(F): F=os.environ.get('CRIMSON_DIR','/tmp/fonts').rstrip('/')+'/'  # sonst CrimsonText-*.ttf aus github.com/google/fonts (ofl/crimsontext) dorthin laden
pdfmetrics.registerFont(TTFont('Crimson',F+'CrimsonText-Regular.ttf'))
pdfmetrics.registerFont(TTFont('CrimsonB',F+'CrimsonText-Bold.ttf'))
pdfmetrics.registerFont(TTFont('CrimsonI',F+'CrimsonText-Italic.ttf'))
from reportlab.lib.fonts import addMapping
addMapping('Crimson',0,0,'Crimson'); addMapping('Crimson',1,0,'CrimsonB'); addMapping('Crimson',0,1,'CrimsonI'); addMapping('Crimson',1,1,'CrimsonB')
GOLD=colors.HexColor('#8a6a1c'); DARK=colors.HexColor('#2a1c10')
pdfmetrics.registerFont(TTFont('Zeichen','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
H1=ParagraphStyle('h1',fontName='CrimsonB',fontSize=20,leading=24,textColor=GOLD,spaceBefore=6,spaceAfter=8)
H2=ParagraphStyle('h2',fontName='CrimsonB',fontSize=14,leading=17,textColor=DARK,spaceBefore=10,spaceAfter=4)
H3=ParagraphStyle('h3',fontName='CrimsonB',fontSize=11.5,leading=14,textColor=GOLD,spaceBefore=6,spaceAfter=2)
P=ParagraphStyle('p',fontName='Crimson',fontSize=10.5,leading=13.6,textColor=DARK,spaceAfter=3)
B=ParagraphStyle('b',parent=P,leftIndent=12,bulletIndent=2)
NOTE=ParagraphStyle('n',parent=P,fontName='CrimsonI',textColor=colors.HexColor('#5a4a3a'))
BOX=ParagraphStyle('box',parent=P,backColor=colors.HexColor('#f3ead6'),borderColor=GOLD,borderWidth=0.6,borderPadding=6,spaceBefore=12,spaceAfter=13)
S=[]
_cw=pdfmetrics.getFont('Crimson').face.charToGlyph
_P0=Paragraph
def Paragraph(t,*a,**k): return _P0(''.join(c if ord(c)<128 or ord(c) in _cw else "<font name='Zeichen' size='8.5'>"+c+'</font>' for c in t),*a,**k)
# Überschriften nie allein am Seitenende
def h1(t): S.append(CondPageBreak(55*mm)); S.append(Paragraph(t,H1))
def h2(t): S.append(CondPageBreak(32*mm)); S.append(Paragraph(t,H2))
def h3(t): S.append(CondPageBreak(24*mm)); S.append(Paragraph(t,H3))
def p(t): S.append(Paragraph(t,P))
def n(t): S.append(Paragraph(t,NOTE))
def box(t): S.append(Paragraph(t,BOX))
def steps(lst):
    for i,t in enumerate(lst,1): S.append(Paragraph(t,B,bulletText=f'{i}.'))
def bullets(lst):
    for t in lst: S.append(Paragraph(t,B,bulletText='•'))
def table(rows,w):
    t=Table([[Paragraph(c,P) for c in r] for r in rows],colWidths=w)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,GOLD),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#efe2c4')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]))
    S.append(t); S.append(Spacer(1,6))

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tb=os.path.join(ROOT,'adventure/gfx/titelbild.png')
S.append(Spacer(1,30))
S.append(Paragraph('Der Gelbe Salon',ParagraphStyle('t',fontName='CrimsonB',fontSize=34,leading=40,alignment=1,textColor=GOLD)))
S.append(Paragraph('Komplettlösung zum Point-&amp;-Click-Adventure',ParagraphStyle('t2',fontName='CrimsonI',fontSize=15,leading=19,alignment=1,textColor=DARK)))
S.append(Spacer(1,14))
if os.path.exists(tb): S.append(Image(tb,width=160*mm,height=100*mm))
S.append(Spacer(1,14))
S.append(Paragraph(f'Stand: {datetime.date.today().strftime("%d.%m.%Y")} · enthält alle 17 Kapitel und alle Enden',ParagraphStyle('t3',parent=P,alignment=1)))
S.append(PageBreak())

h1('Bedienung')
table([['Aktion','So geht es'],
 ['Laufen / Ausgang','Linksklick. Über Ausgängen erscheint ein Pfeil. Doppelklick auf ein Ziel lässt die Figur schneller gehen, auf einen Ausgang wechselt er sofort den Raum.'],
 ['Verben','Unten ein Verb wählen (Gib, Öffne, Nimm, Schau an, Rede mit, Benutze, Drücke, Ziehe), dann auf Objekt oder Person klicken. Rechtsklick führt die Standardaktion aus.'],
 ['Gegenstände kombinieren','„Benutze“ oder „Gib“, Gegenstand im Inventar, dann Ziel.'],
 ['Hervorheben','H oder Tab gedrückt halten: alle benutzbaren Objekte und Ausgänge werden beschriftet.'],
 ['Hinweismappe','Taste N oder „Mappe“ oben in der Leiste: alle gefundenen Hinweise.'],
 ['Charakterbogen','Taste C oder Menü: alle Fertigkeitswerte der Figur (auch bei der Figurenwahl über „Werte“).'],
 ['Optionen','„Optionen“ oben in der Leiste: Musik, Lautstärke, <b>Raumklang</b> (leise Geräusche je Raum: Kaminfeuer, Uhren, Regen, Wind, Tropfen, Straße), Textgeschwindigkeit (langsam, normal, schnell oder <b>nur per Klick</b> – dann bleibt jeder Text stehen, bis man klickt oder die Leertaste drückt), Speichern, Spielstände löschen (zweiter Klick bestätigt).'],
 ['Text weiter','Klick oder Leertaste.']],[45*mm,120*mm])
p('Viele Handlungen hängen von Fertigkeitswürfen ab (oben im Bild eingeblendet). Misslingt ein Wurf, gibt es fast immer einen zweiten Weg; die Lösung nennt beide. Die fünf Figuren haben unterschiedliche Stärken: <b>Hale</b> (Bibliotheksnutzung, Latein), <b>Marchand</b> (Gesang, Charme), <b>Morrow</b> (Mechanik, Faustkampf, Feuerzeug), <b>Albers</b> (Medizin, Psychologie) und <b>Ashby</b> (Malerei, Verborgenes erkennen).')

p('<b>Hinweis-Menü:</b> Wer feststeckt, öffnet oben rechts die kleine <b>Laterne</b> (oder Taste <b>L</b>, oder im Menü „Hinweise“). Das Spiel erkennt, wo man gerade ist, und bietet drei versiegelte Briefe an: <b>Wink</b>, <b>Hinweis</b> und <b>Lösung</b> – jeder öffnet sich erst nach dem vorigen.')
p('<b>Erkenntnisse und Bonuswürfel:</b> Für clevere oder alternative Lösungen gibt es Erkenntnisse. Je drei bringen einen Bonuswürfel. Alle Fundorte stehen im Anhang <b>Bonuswürfel</b>.')
p('<b>Wahnsinn:</b> Sinkt die Stabilität, verändern sich die Räume (vor der Villa nur kurz flackernd, in der Villa dauerhaft). Jede Figur kommentiert das auf ihre eigene Art. Bei starkem Verlust zeigt sich manchmal <b>der Fremde</b> kurz in einem Fenster oder Spiegel – anklicken lässt ihn verschwinden (einmalig −1 Stabilität). Für die Lösung ist er nicht nötig.')
p('<b>Lesen als Versuchung:</b> Die halb verbrannten Seiten aus Oxford lassen sich <b>benutzen</b> (weiterlesen). Jede der drei Stellen kostet mehr Stabilität (1, 2, 3) – aber nur wer sie kennt, kann Vautrin im Salon mit dem Stück antworten.')
h1('Kapitel 1 · London · Henrys Tod')
n('<b>Kapitelwahl:</b> Das Spiel hat 17 Kapitel. London ist zweigeteilt (Kapitel 1 „Henrys Tod“, Montag und Dienstag; Kapitel 2 „Die Beerdigung“, Mittwoch und Donnerstag), Paris ebenso (Kapitel 7 bis zu Févriers Tresor, Kapitel 8 die freien Orte danach). Saint-Malo (5), der Schlussakt (15) und der Morgen danach (16) sind eigene Kapitel, Carcosa ist Kapitel 17. Ein Kapitel wird wählbar, sobald man es im Spiel erreicht hat. „Spielstände löschen“ in den Optionen sperrt auch die Kapitel wieder; gefundene Enden bleiben.')
p('Montag und Dienstag. Alle Londoner Orte stehen von Anfang an auf dem Stadtplan; die folgende Liste gilt für beide Londoner Kapitel, die Fristen stehen gelb unter den Orten.')
h2('Reform Club')
steps(['Mit <b>Pembroke</b> reden: „Wie ist er gestorben?“, „Woran hat Henry gearbeitet?“ und <b>„Was soll ich für Sie tun?“</b> – erst dann kann man gehen. Man bekommt den Schlüssel zu Henrys Wohnung.',
 'Optional: die Übersetzung lesen (Stabilität), Psychologie auf Pembroke (er gibt sich die Schuld).',
 'Durch die Tür verlassen: Der <b>Stadtplan von London</b> öffnet sich.'])
h2('Drei Tage in London')
p('Von Montagnachmittag bis Donnerstagabend hat man sieben Abschnitte bei Tageslicht und drei Abende. Der erste Besuch eines Ortes kostet einen Abschnitt, Oxford zwei. Abends sind Verlag, Museum und Leichenhalle geschlossen. Die Leichenhalle ist nur bis Dienstag offen, die Beerdigung in Highgate nur am <b>Mittwochvormittag</b>. Am Donnerstagabend fährt automatisch der Zug zur Fähre; über „Waterloo“ kann man jederzeit früher abreisen. Kein Ort in London ist Pflicht, außer dem Brief aus Gordon Square.')
h3('Gordon Square 14 – Henrys Wohnung (Pflicht)')
bullets(['<b>Brief aus Paris</b> auf dem Schreibtisch nehmen (Pflicht: Kontakt zu Février, Le Chat Noir). Ohne den Brief reist die Figur nicht ab.',
 'Löschpapier ansehen (Verborgenes erkennen): das Gelbe Zeichen spiegelverkehrt.',
 'Papierkorb: zerrissene Entwürfe (Stabilität). Grammophon: Henrys Platte.',
 'Mrs. Hobbs fragen: an jenem Abend / Besuch (ein Deutscher fragte nach ihm).',
 'Kalender, Fensterbrett, Loch in der Wand ansehen. <b>Wichtig für Paris:</b> Die Hausnummer ist <b>14</b>.'])
n('<b>Rätsel Löschpapier:</b> Das Löschpapier vom Schreibtisch <b>nehmen</b> und benutzen (oder auf das Fenster benutzen): „Gegen das Licht halten“ – die Spiegelschrift wird lesbar: Février, Le Chat Noir, „INTERDIT · 13.III.1896“, „nur zwei Akte“, „Gordon Sq. 14“ – also schon drei Hinweise auf den Tresorcode.')
h3('Scotland Yard – Inspector Barlow')
steps(['„Es geht um Henry Ashcombe“: Selbstmord, eindeutig – nur das Lachen gefällt ihm nicht.',
 '„Dürfen wir die Akte sehen?“ – gelingt sofort, wenn man den Brief aus Paris hat (sonst Überzeugen). Man erhält das <b>Polizeifoto</b> und den Hinweis auf Dr. Ainsworth und die Beerdigung.',
 '„Können Sie uns in Paris helfen?“ – mit Polizeifoto und Brief (oder dem Tinten-Fund aus der Leichenhalle) leichter: <b>Empfehlung an Inspecteur Lavergne</b>.'])
h3('St Pancras Mortuary – Dr. Ainsworth (Rätsel: die Lupe)')
steps(['Ainsworth nach der Todesursache fragen.','Den Toten ansehen: Unter den Nägeln ist etwas Gelbes, mit bloßem Auge nicht erkennbar (Albers schafft es mit Medizin direkt).',
 'Ainsworth um den <b>Bericht</b> bitten – er geht zu den Kühlfächern und sucht.','Jetzt die <b>Lupe vom Instrumentenwagen</b> nehmen und auf Henry benutzen: das Gelbe Zeichen in der Handfläche. Die Lupe wird zurückgelegt. Hale braucht sie nicht: Seine eigene Leselupe genügt.'])
h3('Oxford – Magdalen College (zwei Abschnitte)')
steps(['Mit <b>Mr. Pike</b> über den Professor reden (Überreden): Pembroke schläft nicht und summt.','Danach Pike fragen, was im Kamin verbrannt wurde.',
 'Den <b>Kamin</b> untersuchen (nach Pikes Hinweis leichter): <b>halb verbrannte Seiten</b> – Pembroke hat die Übersetzung selbst gelesen.','Briefbündel lesen (17 Jahre Briefe mit Février).',
 '<b>Alternative:</b> Pembrokes <b>Schreibtisch</b> hat ein Zahlenschloss „Seit wir schreiben“. Die Briefe verraten 17 Jahre Korrespondenz: 1925 − 17 = <b>1908</b>. In der Schublade: <b>Pembrokes Notizbuch</b>.',
 'Zurück im Reform Club Pembroke die Seiten <b>oder</b> das Notizbuch zeigen: Er gesteht und will das Manuskript für sich.'])
h3('Halloran &amp; Price, Fleet Street – Archiv-Rätsel')
p('Mr. Price fragen, woran Henry arbeitete, dann nach Interessenten (Charme). Alternativ den <b>Archivschrank</b> öffnen. Lösung: Der Brief kam, „als der Drucker streikte“; der Streik war „zwei Monate vor der Sommerpause“, die Sommerpause ist im August → <b>Schublade Juni</b>. Inhalt: Adler wollte eine englische Fassung des Stücks für Filmzwischentitel.')
h3('British Museum')
p('Die gebundenen Zeitungen vorn links lesen (Bibliotheksnutzung): Das Stück wurde 1896 nach einer Vorstellung verboten, drei Zuschauer kamen nach Charenton.')
steps(['<b>Rätsel Zettelkatalog</b> (ohne Würfelwurf): Den Katalog benutzen. Unter <b>O–R</b> steht „Roi en Jaune, Le … → s. Œuvre, Théâtre de l\'“. Die Karte „Œuvre, Théâtre de l\'“ in derselben Schublade nennt die Signatur <b>11795.k.31</b> → <b>Leihschein</b>.',
 'Den Leihschein an den <b>Lesepulten</b> abgeben: Programme von 1896 (Verbot, Charenton) und der <b>Katalog von 1896</b> – Vautrin ersteigerte damals die weiße Maske.'])
h3('Highgate – Beerdigung (nur Mittwochvormittag)')
steps(['Mrs. Hobbs ansprechen – sie summt die Melodie.','Den <b>Mann in Grau</b> anklicken: Er zieht den Hut und verschwindet.','Die Stelle, wo er stand, untersuchen: <b>Manschettenknopf</b>. Im Zug kann man ihn dem summenden Mann zeigen.'])

h2('London: Zeit und Fristen')
p('London hat sieben Tagesabschnitte bei Tageslicht und drei Abende. Nur der erste Besuch eines Ortes kostet einen Abschnitt, Oxford zwei. Reform Club, Gordon Square, Soho und das Embankment kosten nie etwas. Befristet sind drei Orte, das steht gelb auf dem Stadtplan: die Leichenhalle bis Dienstagnachmittag, die Beerdigung in Highgate nur am Mittwochvormittag, Oxford spätestens am Donnerstagvormittag. Vor dem Verpassen fragt das Spiel nach. Eine Reihenfolge, in der alles passt: Montag Scotland Yard, Dienstag Leichenhalle und Museum, Mittwoch Highgate und Verlag, Donnerstag Oxford. Scotland Yard ist auch abends offen. Abends beendet das Russell Hotel auf dem Stadtplan den Tag.')
h2('Die Nächte im Russell Hotel und der Traum')
p('Wechselt in London der Tag, landet man abends im <b>Russell Hotel, Zimmer 9</b>. Am Waschtisch gibt es einmal etwas Stabilität, am Schreibtisch liest man die Notizen, hinaus kommt man erst am Morgen. <b>Bett benutzen</b> = schlafen.')
steps(['In der ersten Nacht träumt man: dasselbe Zimmer, zu lang, mit einem schwarzen See unter zwei Monden. Umsehen kostet nichts; nach der zweiten Handlung steigt das <b>Blätternde</b> aus dem Wasser und verfolgt dich von da an von selbst, auch wenn du nichts tust. Jede Handlung lässt es einen Satz nach vorn machen. Packt es dich, wachst du mit hohem Stabilitätsverlust auf. Ausweichen: unten am Bildrand an ihm vorbeilaufen.',
 '<b>Bett ansehen</b>: Darin liegst du selbst. Den Schläfer muss man wecken.',
 '<b>Krug</b> vom Waschtisch nehmen, am <b>schwarzen Wasser</b> füllen, mit dem <b>Bett</b> benutzen: Du wachst auf und bekommst Stabilität zurück.',
 'Freiwillig: das Wesen <b>ansprechen</b> und seine Seite lesen (−3 Stabilität, dafür ein Bonuswürfel). Den vollen Krug dem Wesen hinhalten treibt es einmal zurück und hält es neun Sekunden auf. Die Tür führt nur im Kreis.'])
p('<b>Zweite Nacht: der Lesesaal.</b> Ein runder Lesesaal, in dem es Karteikarten schneit. Nach der zweiten Handlung tritt die <b>Registratorin</b> aus den Regalen und verfolgt dich von selbst. Sie steht zuerst zwischen dir und dem Pult: nach rechts locken, dann unten am Bildrand zurücklaufen.')
steps(['<b>Beleuchtetes Pult ansehen</b>: Im Leihbuch steht, dass man nur mit gestempelter Karte durch die Öffnung im Boden hinauskommt.',
 'Eine <b>fallende Karte</b> fangen oder im <b>Zettelkatalog</b> die Schublade mit dem eigenen Namen öffnen: „Siehe unter: Schläfer“.',
 'Im Zettelkatalog die Schublade <b>„Schläfer“</b> öffnen: die eigene Karteikarte. Am <b>Pult</b> stempeln, dann die <b>Öffnung im Boden</b> benutzen.',
 'Freiwillig: Die Karte „Ashcombe, Henry“ aus dem Katalog der Registratorin <b>geben</b>, dann trägt sie sie erst zurück und bleibt elf Sekunden dort stehen. Sie <b>ansprechen</b> und nach Henry fragen kostet 3 Stabilität und bringt einen Bonuswürfel.'])
p('<b>Dritte Nacht: die Beisetzung.</b> Ein Friedhof mit Parkettreihen vor einem offenen Grab, darüber ein gelber Vorhang. Die <b>Trauernde</b> hat sechs Hände; ab der zweiten Handlung zieht mit jeder Handlung und zusätzlich alle elf Sekunden eine Hand am Vorhang. Bei der sechsten ist er offen und man wacht mit Stabilitätsverlust auf.')
steps(['Von den <b>Parkettreihen</b> den Programmzettel nehmen: „Das Stück endet, wenn das Rampenlicht erlischt.“ (Hinweis, nicht zwingend.)',
 'Vom <b>offenen Grab</b> eine Handvoll Erde nehmen und mit dem <b>Rampenlicht aus Grablichtern</b> benutzen: Das Stück fällt aus, man wacht erholt auf.',
 'Freiwillig: Das <b>Klavier</b> spielen lässt die Trauernde einmal zwei Hände von der Schnur nehmen. Sie <b>ansprechen</b> und unter den Schleier sehen kostet 3 Stabilität und bringt einen Bonuswürfel.'])
h1('Kapitel 2 · London · Die Beerdigung')
p('Mittwoch und Donnerstag. Am <b>Mittwochvormittag</b> wird Henry in <b>Highgate</b> beerdigt (nur dann): mit Pembroke und Mrs. Hobbs reden, den Mann in Grau ansprechen, im Gras den <b>Manschettenknopf</b> nehmen. Wer nach <b>Oxford</b> will, fährt spätestens am Donnerstag früh: Die Reise kostet beide Tagesabschnitte. Am Donnerstagabend geht der Zug zur Fähre von selbst; vorher fragt das Spiel nach. Was an den Kernorten zu tun ist, steht in Kapitel 1 unter „Drei Tage in London“. Die folgenden Orte sind freiwillig und kosten keine Zeit.')
h2('Optional: London, Soho und das Embankment')
p('Zwei Orte auf dem Londoner Stadtplan, die keine Zeit kosten. Soho ist nur tagsüber offen, das Embankment nur an den Abenden.')
steps(['<b>Soho, Maskenwerkstatt Finch.</b> Die Gehilfin fragen: „Was sind das für weiße Masken?“, dann „Nach welchem Gesicht sind sie gemacht?“. Danach die <b>Gipsabgüsse</b> auf dem Bord ansehen und am mittleren drei Dinge anklicken: das <b>Gesicht</b>, den <b>Anhänger</b>, das <b>Stroh</b> der Kiste. Ertrag: Erkenntnis, Eintrag in der Mappe, ein Bonuswürfel.',
 'Die Gehilfin noch einmal ansprechen: „Neunundneunzig. Stimmt die Zahl?“ Sie gibt den <b>Durchschlag des Frachtbriefs</b>. Wer ihn später auf dem Schiff Finch im Laderaum gibt, bekommt einen weiteren Bonuswürfel.',
 '<b>Embankment bei Nacht.</b> Den Kaffeemann fragen: „Eine ruhige Nacht?“ und „Wo genau steht er?“. Dann die <b>Brüstung</b> ansehen und im Spiegelbild die <b>zwei Monde</b>, die <b>Türme</b> und die <b>Gestalt links</b> anklicken. Im <b>Hut</b> rechts steckt eine Fahrkarte. Ertrag: Erkenntnis, Eintrag, ein Bonuswürfel, und ein Nachsatz bei der Abfahrt in Waterloo.'])
h2('Optional: London, Wapping, Somerset House und Bethlem')
p('Drei weitere Orte ohne Zeitkosten. Sie erscheinen erst auf dem Stadtplan, wenn Mrs. Tilney im Sphinx Theatre davon erzählt.')
steps(['<b>Sphinx Theatre.</b> Nach dem Lichtpult Mrs. Tilney fragen: „Auf dem Foto stehen fünf Kisten. Wo sind sie geblieben?“ (sie gibt den Lagerschein, Wapping erscheint) und „Wer stand damals an diesem Lichtpult?“ (Somerset House erscheint).',
 '<b>Lagerhaus in Wapping.</b> Mit Mr. Pruett reden, dann das Lagerbuch öffnen und alle vier Zeilen zu den Kisten anklicken. Das gibt einen Bonuswürfel. In Bucht 5 liegt die Zollplombe. Sie erklärt später den Frachtraum der Hyades.',
 '<b>Somerset House.</b> Mit Mr. Amory reden, dann am Pult den Kalender der Testamente öffnen. Richtig ist der dritte Eintrag: Ada Quill, Lower Marsh, Ehefrau des Albert Quill. Du bekommst die Abschrift, Bethlem erscheint.',
 '<b>Bethlem Hospital.</b> Albert Quill schweigt, bis du das gelbe Glas bei ihm benutzt. Danach fragt er nach dem Lichtstand. Richtig: „Weiß aus, Gelb ganz, Blau halb, Rot aus.“ Das kostet einen Punkt Stabilität und gibt einen Bonuswürfel und eine Notiz, die in der Mappe den Schluss „Licht“ stützt.'])
h2('London: Sphinx Theatre in Lambeth')
bullets(['Nur bei Tag, kostet keine Zeit. Mrs. Tilney nach den Franzosen und der Probe fragen, dann um das Licht bitten.',
 'Der Lichtstand steht im Regiebuch auf dem Tisch: <b>Weiß aus, Gelb ganz, Blau halb, Rot aus</b>. Fund: Probenfoto und gelbes Glas.'])
h1('Kapitel 3 · Die Überfahrt')
p('Die Fähre S.S. Hyades gerät in einen Sturm. Schauplätze: Salon, Deck, Kabinengang, Laderaum.')
steps(['Im Salon mit dem Steward <b>Collins</b> reden: „Wer zählt da unten?“. Erst wer nach dem Namen fragt, kann ihn überreden.',
 'Kabine 9 (freiwillig, verrät viel über die Masken): Collins überreden. Misslingt das: an Deck die <b>Schiffsglocke</b> benutzen, dann im Salon den Schlüssel vom <b>Schlüsselbrett</b> nehmen. In der Kabine liegt das <b>Auftragsbuch</b>.',
 'Collins nach etwas gegen den Seegang fragen: <b>Cognac</b>. Dem Schiffsjungen <b>Tom</b> den Cognac geben und seine <b>Sturmlaterne</b> nehmen.',
 'An Deck rechts die Stiege in den Laderaum. <b>Kistenwand benutzen</b>: die helle Kiste rechts hinausschieben. Nach dreißig Zügen kann man Tom rufen.',
 'Hinter den Kisten sitzt der Maskenbildner <b>Finch</b>. Ihm den Cognac geben, dann redet er.'])
h2('Überfahrt: das übrige Schiff')
bullets(['Im Rauchsalon führt der <b>Gang zu den Kabinen</b> weiter: hinauf zum Funkraum, hinunter zur Maschine.',
 '<b>Funkraum:</b> Mit dem Funker reden, nach dem Störer fragen und es selbst versuchen. Kladde und Kalender ansehen. Grob auf <b>1900</b>, fein auf <b>25</b> stellen: Der Funker schreibt den Funkspruch mit.',
 '<b>Maschinenraum:</b> Mit dem Maschinisten reden und Hilfe anbieten. Am Fahrstand die drei Zeiger ins Grüne bringen: <b>links, links, Mitte</b>. Danach ist das Schott nach achtern frei.',
 '<b>Achterer Frachtraum:</b> Die fünfte Kiste zweimal ansehen. Das Zahlenschloss öffnet mit der Zahl, bei der Finch immer abbricht: <b>100</b>. Darin liegt ein Frachtzettel.',
 '<b>Traum vom Kessel:</b> Im Rauchsalon die <b>Polsterbank benutzen</b> und die Augen schließen. Im Kesselraum die <b>Putzwolle</b> vom Kohlenhaufen nehmen und mit dem <b>Maschinentelegrafen</b> benutzen (STOP). Dann den <b>Ventilschlüssel</b> vom Haken links nehmen und mit dem <b>Schott</b> rechts benutzen. Dem Heizer ausweichen; die Putzwolle hält ihn einmal auf. Wer mit ihm redet und in die Glut sieht, verliert Stabilität, bekommt aber einen Bonuswürfel und einen Wink für das Schloss im Frachtraum.',
 'Sobald Finch beruhigt ist, endet die Überfahrt. Das Spiel fragt vorher nach und nennt, was noch offen ist.'])
h1('Kapitel 4 · Kervys')
p('Nach dem Schiffbruch strandet man im bretonischen Fischerdorf. Das Leuchtfeuer ist aus, zwei Boote sind noch draußen. Schauplätze: Gasthof, Hafen, Kapelle, Nanigs Haus, Leuchtturm, Laternenraum, Watt.')
steps(['<b>Turmschlüssel:</b> In der Kapelle die drei Gedenktafeln lesen und mit Abbé Kerdrel oder der Wirtin Rozenn reden. Der Schlüssel liegt im <b>braunen Votivschiff ganz rechts</b> (Votivschiffe benutzen).',
 '<b>Petroleum:</b> Die Blechkanne am Schuppen beim Leuchtturm nehmen (sie verschwindet aus dem Bild), am Fass im Hafen füllen, oben in den Kessel leeren.',
 '<b>Das Lied der Steine:</b> Bei Nanig die Spieldose anhören. Im Watt die Steine in dieser Reihenfolge benutzen: größter, kleinster, schiefer Stein, dann beide Zwillinge; den glatten auslassen. Danach gibt Goulven das <b>Prisma</b> heraus.',
 '<b>Laternenraum:</b> Das Prisma in das Loch der großen Linse setzen. Blendenwerk: offen, zu, offen, zu, offen, offen, dann vier zu (jede Drehung davon gilt), dann „Probelauf“. Zum Schluss die Kurbel benutzen.',
 'Nanig gibt zum Abschied das <b>Wiegenlied</b>, die Spieldose und, wer ihr die Wahrheit sagt, ein <b>Kinderbild von Hélène</b>. Beides hilft im Theater und in Carcosa.'])
h2('Optional: Kervys, Strand und Friedhof')
p('Beide Orte sind freiwillig und kosten nichts. Sie stehen auf der Karte von Kervys, sobald man mit Yann gesprochen (Strand) und die Kapelle betreten hat (Friedhof). Vor dem Anzünden des Leuchtfeuers fragt das Spiel nach, wenn hier noch etwas offen ist.')
steps(['<b>Strand.</b> Das <b>Rettungsboot</b> benutzen: Darunter klopft etwas, kurz, kurz, lang. Bei den Stufen den <b>Riemen</b> nehmen und mit dem Boot benutzen. Die <b>Glocke</b> aufheben.',
 '<b>Kapelle.</b> Die Glocke <b>Abbé Kerdrel</b> geben. Er hängt sie auf und lässt läuten: 3 Stabilität, ein Bonuswürfel.',
 '<b>Friedhof.</b> Den <b>hellen Stein</b> und die <b>Grablaterne</b> ansehen. Danach in der Kapelle eine <b>Opferkerze</b> nehmen und mit der Grablaterne benutzen: 2 Stabilität, ein Bonuswürfel, und ein Hinweis auf die Stimme im Watt.',
 'Die <b>fünfte Kiste</b> am Strand kann man ansehen und anfassen. Öffnen lässt sie sich nicht.'])
h1('Kapitel 5 · Saint-Malo')
p('Freitagabend, eine Stunde Aufenthalt vor dem Nachtzug. Alles hier ist freiwillig; das Tor rechts am Quai führt zum Zug und fragt vorher nach.')
bullets(['<b>Quai:</b> Mit dem Zöllner Caradec reden. Links liegt das Hafenamt, rechts die Reederei, ganz rechts das Tor zum Zug.',
 '<b>Hafenamt, Seekarte:</b> Feuer wählen und die Peilung setzen: <b>Moines 120°, Arche 235°, Kervys 355°</b>. Ergebnis ist das Blatt mit der Peilung.',
 '<b>Reederei, Kartei:</b> Der Kette folgen: Lade <b>1925</b>, dann <b>1922</b>, dann <b>1895</b>. In der Lade 1895 unter <b>Aldebaran</b> nachsehen. Der Name steht erst zur Wahl, wenn man ihn gehört hat: Schiffsmodell ansehen, Hafenbuch 1895 im Hafenamt öffnen, Peilungen lösen oder Mlle Le Bihan fragen. Dann gibt es den Ladeschein.',
 'Den <b>Ladeschein</b> dem Zöllner geben: Er öffnet das Strandgut und gibt die Zollplombe heraus.',
 'Das <b>Tor</b> fragt nach, bevor der Zug fährt.'])
h1('Kapitel 6 · Der Nachtzug')
p('Ein kleiner Küstenzug dritter Klasse nimmt uns mit nach Paris. Im Abteil steht der <b>summende Mann</b>.')
steps(['Mit dem summenden Mann reden (Psychologie verrät, dass er jeden im Zug beobachtet).',
 'Eine <b>Sitzbank benutzen</b>. Beim ersten Versuch fährt der Zug in einen <b>Tunnel</b>, die Laternen gehen aus.',
 'Im Dunkeln: in den <b>Fischkörben</b> liegen <b>Schwedenhölzer</b> (wer ein Feuerzeug oder Streichhölzer hat, braucht sie nicht). Damit den <b>Koffer im Gepäcknetz</b> öffnen: acht Theaterkarten für Reihe 9, Platz 1 bis 8. Dann eine <b>Sturmlaterne</b> anzünden. Wer zu lange wartet, verliert Stabilität, und der Tunnel endet von selbst.',
 'Wieder hinsetzen: Die Figur schläft ein. Nach Chartres liegt auf dem Klapptisch die gelbe <b>Theaterkarte (Reihe 9, Platz 9)</b>. Mitnehmen, sie öffnet später die Villa. Wer den Manschettenknopf aus Highgate hat, gibt ihn vorher dem Mann.'])
box('<b>Namen und Vorwissen:</b> Die Figur kennt nur, was sie erfahren hat. Beim ersten Gespräch fragt das Spiel, ob man sich nach dem Namen erkundigt. Ohne Namen fallen Überreden, Charme, Psychologie und ähnliche Ansätze bei dieser Person weg, und unbekannte Personen heißen im Text nur „der Steward“ oder „die Wirtin“. Fragen, deren Stichwort man noch nicht gehört oder gelesen hat, erscheinen erst danach.')
h1('Kapitel 7 · Paris · Le Chat Noir')
box('<b>Bedienung:</b> Karte, Hinweismappe, Optionen und Speichern liegen im <b>Menü</b>: Taste <b>Esc</b> oder das kleine <b>≡</b> ganz oben links. Direkt: N = Mappe, K = Villa-Karte (Grundriss mit Erdgeschoss, Obergeschoss und Keller; noch nicht besuchte Räume liegen im Dunkeln, Treppen sind blau markiert), H/Tab = Hotspots zeigen, F5 = Speichern auf einem von <b>3 festen Speicherplätzen</b> (bleiben beim Neuladen und bei Spiel-Updates erhalten; Laden über das Menü oder „Spielstand laden“ im Titel).')
h2('Rue Mouffetard: in den Laden kommen')
steps(['Mit <b>Madame Picard</b> (Fischstand) reden: „Gibt es einen Zweitschlüssel?“ – unter dem Blumentopf, aber die Katze Mephisto sitzt daneben.',
 'Picard nach einem <b>Fisch für die Katze</b> fragen: Sardine.','Die Sardine der Katze geben – sie springt herunter und verschwindet.',
 'Den <b>Blumentopf</b> anheben: Ladenschlüssel. Ladentür benutzen.'])
p('<b>Reisekasse:</b> Am Gare Montparnasse findet man Pembrokes Umschlag mit 60 Francs (Inventar). Zeitung 1 F, Café in der Rotonde 2 F, Pernod für Brun 5 F, Bestechung von Madame Boissard 10–50 F. Das Geld reicht für alles Nötige; wer klug spart, kann die sichere 50-Francs-Bestechung nehmen.')
p('Über den Stadtplan erreicht man außerdem: Gare Montparnasse (Zeitungsjunge: Le Matin), Quai der Bouquinisten und das Théâtre de l\'Œuvre (Portier).')
p('<b>Neue Orte auf dem Stadtplan:</b> Café La Rotonde ist von Anfang an da. Hotel Lutetia erscheint, wenn man „Le Matin“ liest oder Février nach den Proben fragt. Die Préfecture, wenn Février nach einem ehrlichen Polizisten gefragt wird (oder mit der Empfehlung von Scotland Yard). Die Bibliothèque nationale, wenn Février nach 1896 gefragt wird. Die Rue de la Gaîté nennt Anatole Brun in der Rotonde.')
h2('Buchladen: das Regal-Rätsel (HASTUR)')
steps(['Auf der Theke den <b>Umschlag</b> nehmen: Févriers Zettel mit fünf Regeln. Sie stehen danach auch in der <b>Hinweismappe</b> (N), bis das Regal gelöst ist.','Die <b>Lücke im Regal</b> benutzen: sechs Bände, je zwei anklicken zum Tauschen. Unten „Zettel lesen“ zeigt die Regeln.'])
box('<b>Herleitung:</b> (1) Der blaue Band (Bierce) steht ganz links → Platz 1. (2) Der rote (Baudelaire) direkt daneben → Platz 2. (5) Der braune (Hugo) lehnt an einer Seitenwand – links ist besetzt, also <b>Platz 6</b>. Übrig sind Platz 3–5 für Poe, Chambers, Nerval. (3) Chambers folgt direkt auf Poe und (4) Nerval steht rechts von Chambers → Poe 3, Chambers 4, Nerval 5.<br/><b>Reihenfolge: Bierce · Baudelaire · Poe · Chambers · Nerval · Hugo</b>. Auf den Rücken leuchten die Buchstaben <b>H A S T U R</b>.')
steps(['Das <b>Buchstabenschloss</b> am Vorhang benutzen und <b>HASTUR</b> einstellen (oben klicken = vorwärts, unten = rückwärts). Der Durchgang zum Hinterzimmer ist offen.'])
h2('Hinterzimmer: die drei Porzellankatzen')
p('Die Karte an der Uhr lesen: Eine Katze sagt immer die Wahrheit, zwei lügen; in einer liegt der Schlüssel.')
box('Schwarz: „Der Schlüssel ist nicht in mir.“ · Weiß: „Der Schlüssel ist in der gelben Katze.“ · Gelb: „Der Schlüssel ist nicht in mir.“<br/>Läge der Schlüssel in der gelben, sagten Weiß <i>und</i> Schwarz die Wahrheit – zu viele. Läge er in der weißen, sagten Schwarz und Gelb die Wahrheit – zu viele. Nur wenn er in der <b>schwarzen</b> liegt, ist genau eine Aussage wahr (Gelb). → <b>Schwarze Katze</b> nehmen: Eisenschlüssel.')
h2('Keller und Février')
steps(['Zurück in den Laden, den <b>Teppich</b> ziehen: Falltür. Den <b>Eisenschlüssel</b> auf die Falltür benutzen und hinabsteigen.',
 'Mit <b>Février</b> reden (an der Druckerpresse). Wichtig: nach dem <b>Tresor</b> fragen – er nennt drei Rätsel statt Zahlen – und nach Colette (seine Nichte serviert heute in der Villa).'])
h2('Der Tresor-Code 96 – 14 – 2')
box('Février: (1) „das Jahr, in dem man das Stück verbot – nur die letzten zwei Ziffern“ · (2) „die Hausnummer der Tür, hinter der Henry starb“ · (3) „wie viele Akte es hat“.<br/>'
    '<b>(1) 96:</b> Der Theaterzettel trägt die Uraufführung am <b>13. März 1896</b> mit dem Stempel „INTERDIT“. Den Zettel bekommt man im Buchladen (Bibliotheksleiter nach rechts schieben, hinaufsteigen, oberstes Brett) oder vom Portier am Théâtre de l\'Œuvre. Auch die gelbe Plakatecke an der Litfaßsäule zeigt „13 MARS 1896“.<br/>'
    '<b>(2) 14:</b> Henry wohnte in <b>Gordon Square 14</b> (London, Mrs. Hobbs’ Haus).<br/>'
    '<b>(3) 2:</b> „Le Roi en Jaune“ hat <b>zwei Akte</b> („Drame en deux actes“ auf dem Theaterzettel). → Tresor im Hinterzimmer: Scheiben auf <b>96, 14, 2</b> drehen (Klick links/rechts ±1, Rechtsklick ±10), dann den Griff.')
p('Im Tresor: die <b>Einladung für „M. Lambert“</b>. Danach erscheint der graue Mann im Hof. Das Kapitel endet mit der Fahrt nach Saint-Cloud.')

h1('Kapitel 8 · Paris · Die Stadt')
p('Sobald der Tresor offen ist, liegt die Einladung im Gepäck. Bis zum Abend ist Zeit für die freien Orte. Nichts davon ist Pflicht, alles bringt Hinweise, Bonuswürfel oder Gegenstände für die Villa.')
h2('Paris: Wann es zur Villa geht')
p('Paris hat keine Uhr. Sobald man mit Février gesprochen und die Einladung aus dem Tresor hat, fragt die Figur, ob es schon nach Saint-Cloud gehen soll. Wer „Noch in Paris bleiben“ wählt, kann alle Orte in Ruhe besuchen und fährt später selbst ab: auf dem Stadtplan über „Zur Villa fahren“ oder mit einem Taxi am Gare Montparnasse. Danach gibt es kein Zurück nach Paris.')
h2('Optional: Café La Rotonde und die leeren Zimmer')
steps(['Über den Stadtplan ins <b>Café La Rotonde</b> (Montparnasse). Die <b>Serviette</b> mit den Türmen vom mittleren Tisch nehmen („Carcosa, vu de la loge“).',
 'Mit <b>Anatole Brun</b> reden: Charme (oder nach der Probe fragen, oder ein <b>Cadavre exquis</b> spielen – immer die träumerische Fortsetzung wählen: Vogelkäfig, Uhrzeiger, Muschel) → „Ich habe <b>neun</b> Schauspieler gezählt.“ Nach den Schauspielern fragen → Adresse <b>Rue de la Gaîté 14</b> (neuer Ort auf dem Stadtplan).',
 'In der Pension mit <b>Madame Boissard</b> reden: Mitleid (Psychologie) oder Geld → <b>Schlüssel der Pension</b>. Beim Geld wählt man die Summe: 50 Francs klappen sicher, 30 mit guter, 10 mit schlechter Chance (dann ist sie beleidigt – Mitleid geht weiterhin). Danach erzählt sie von der Nacht zum 21. Juni.',
 'Die Zimmer sind jetzt begehbar (Schlüssel benutzen, dann hineingehen). Zimmer 1: Stuhl mit Ballettschuhen benutzen · Zimmer 2: Schminktisch benutzen → Spiegel „Avez-vous vu le Signe Jaune?“ · Zimmer 3: Handabdrücke ansehen, <b>Nachttisch</b> benutzen → Theaterzettel mit neun Rollen und das <b>Foto der drei</b> · Zimmer 4: den <b>Schrank</b> benutzen, Verborgenes erkennen (schwer; beim zweiten Versuch leichter) → <b>Théos Brief</b> · Waschraum: acht Zahnbürsten.'])
steps(['<b>Koffer in der Kammer</b> (Zahlenschloss): In Zimmer 1 steckt in Ninons Ballettschuh der Zettel „unsere Nacht – erst der Tag, dann der Monat“. Madame Boissard nennt die Nacht zum <b>21. Juni</b> → Rädchen auf <b>2 – 1 – 6</b>. Im Koffer: <b>Ninons Rollenheft</b> (Hinweis: Der Souffleur lässt das Buch nur los, wenn das Licht ausgeht).'])
n('Das Foto kann man im Theater einem der Blassen zeigen (Gib/Benutze): Paul Ressac reagiert für einen Moment.')
h2('Optional: Lutetia, Préfecture, Bibliothèque nationale, Charenton')
steps(['<b>Hotel Lutetia</b> (Stadtplan): Solange Adler zusieht, gibt er Tuch und Filmdose nicht her. <b>Ablenken:</b> Mit Adler reden → „(Ablenken) Ist das unten auf dem Boulevard nicht Oberle?“ – er geht zur Balkontür und dreht einem den Rücken zu. Jetzt schnell das <b>Tuch</b> vom Gestell ziehen und die <b>Filmdose</b> (eigener Gegenstand auf dem unteren Brett) nehmen; nach kurzer Zeit kommt er zurück. <b>Alternativ:</b> normal mit ihm reden – dann klingelt das Telefon und Adler eilt in die Halle.',
 'Das <b>Tuch</b> vom Gestell ziehen (Animation): ein Projektor. Projektor <b>benutzen</b> → Adlers Probefilm an der Wand: neun Gestalten (Stabilitätsverlust). Die <b>Filmdose</b> vom unteren Brett nehmen. Papiere auf dem Schreibtisch lesen.',
 'Die Filmdose Adler geben (im Hotel oder in der Villa) → <b>Handel: freies Geleit</b> (Alternative zum Telegramm). Wer sie mit dem Feuerzeug verbrennt, verliert diesen Handel.',
 '<b>Préfecture de Police</b>: Inspecteur <b>Lavergne</b> überzeugen – am sichersten mit <b>Barlows Empfehlung</b> (aus London), alternativ das <b>Foto der drei</b> zeigen oder Überzeugen-Probe. Man erhält den <b>Passierschein</b>.',
 'Den <b>Aktenschrank</b> öffnen (Zahlenschloss, nach Jahr der Genehmigung): <b>1924</b> (der Gärtner in Saint-Cloud verrät „Frühjahr ’24“) → <b>Bauakte</b>: Castel genehmigte den Bau ohne Prüfung; Altgang vom Weinkeller zum Seineufer; L. Roux, J. Morel und M. Dutrieux, „Unfall – nicht melden“.',
 'Lavergne fragen, ob er am Samstag kommt → „Zwei Männer ans Tor“: Gendarmen warten am Ende (Epilog).',
 '<b>Bibliothèque nationale</b>: Bei Mlle. Dufresne eine Zeitung bestellen: <b>Le Figaro, März 1896</b> (Hinweis: Katalog von 1896 „mars 1896“; den Katalog zeigen, dann nennt sie den Monat). Am <b>Lesetisch</b> lesen → Anselme Roche kam nach Charenton (neuer Ort), Requisiteur S. Vautrin.',
 'Mit dem Passierschein das <b>Archivgitter</b> öffnen → <b>Polizeibericht 1896</b>: Das Stück endete, als das Licht ausging und das Soufflierbuch verbrannte.',
 '<b>Asile de Charenton</b> (nur mit Passierschein): Anselme Roche beruhigen – <b>Klavier</b> spielen, Serviette geben oder Psychologie. Dann reden: „Löscht das Licht. Verbrennt das Buch. Bevor er die Maske abnimmt.“'])
h2('Optional: Eiffelturm, Notre-Dame, Katakomben, Louvre')
p('<b>Die Stadtpläne</b> von Paris und London sind doppelt so groß wie der Bildschirm. Die Pfeile am Rand blättern weiter, ein Klick auf die kleine Übersicht oben rechts springt dorthin. Die rote Linie läuft von jedem Ort zu jedem über die Straßen, die Karte fährt mit. Sehenswürdigkeiten (Eiffelturm, Notre-Dame, Katakomben, Louvre, Opéra, Père Lachaise, Dorf Saint-Cloud) erscheinen in einem neuen Spiel nach und nach: Jede Fahrt zu einem neuen Ort bringt die nächstgelegene auf die Karte. Orte, an denen alles Wichtige getan ist, werden grau abgehakt und bleiben erreichbar.')
p('Vier weitere Orte kommen so nach und nach auf den Stadtplan. Keiner ist Pflicht, keiner hat eine Sackgasse. Jeder bringt eine Erkenntnis, einen Eintrag in der Mappe und einen Bonuswürfel.')
steps(['<b>Eiffelturm</b>: Mit <b>Funker Lenoir</b> reden → „Sie sehen müde aus“ → „Lassen Sie mich den Sender suchen“. Am Empfänger das <b>Protokoll</b> links unten lesen (1850, 1875, 1900). Mit dem <b>rechten Knopf</b> die Welle auf <b>1925</b> stellen, dann auf den <b>Kopfhörer</b> rechts unten klicken. Lenoir peilt 255 Grad. Am <b>Orientierungstisch</b> „255 Grad: Saint-Cloud“ wählen. Danach zeigt das Fernrohr das Haus (kostet 1 Stabilität, freiwillig).',
 '<b>Notre-Dame</b>: Die <b>Figur mit Maske</b> zwischen der zweiten und dritten Chimäre ansehen. Mit <b>Türmer Gaudry</b> reden → „Die mit der Maske. Seit wann sitzt sie da?“ Sie wechselt den Platz und sitzt nun ganz rechts. Dort <b>nehmen</b> → „(Die Augen schließen und zugreifen)“ → <b>Schmaler Papierstreifen</b> (die fehlende Liedzeile).',
 '<b>Katakomben</b>: Mit <b>Aufseher Dutilleul</b> reden → Theatertruppe → „Lassen Sie mich hineingehen“ (Laterne) → „Wie finde ich den Weg?“. An den drei Kreuzungen: <b>Mitte</b> (der Strich an der Decke), dann <b>rechts</b> (die Schädel sehen weg), dann <b>links</b> (dort ist es still). Ein falscher Gang führt ohne Verlust zurück zum Anfang. Im Saal die <b>geritzte Wand</b> rechts ansehen: acht Namen, der neunte „lui-même“. Beim Hinaufgehen bleibt die Laterne bei Dutilleul.',
 '<b>Louvre</b>: Mit der Kopistin <b>Odile Marchais</b> reden → „Was malen Sie da?“ → „Wer hat dieses Bild bei Ihnen bestellt?“ → „Zeigen Sie mir, was er verlangt hat“. Auf der Leinwand das <b>leere Boot</b>, die <b>bleiche zweite Sonne</b> oben links und das <b>gelbe Zeichen</b> unten rechts anklicken. Ihr Rat wirkt später in der Villa: Wer in der Galerie das Tuch vom Bild zieht, bekommt einen dort erlittenen Stabilitätsverlust sofort zurück.'])
h2('Paris: Opéra und Père Lachaise')
bullets(['Beide Orte stehen auf dem Stadtplan und kosten keine Zeit.',
 '<b>Opéra:</b> Den Feuerwehrmann Mercier ansprechen und hinuntersteigen. Am Pfeiler die fünf Ringe in der Folge des Wiegenlieds anschlagen; rechts unten lässt es sich vorspielen. Von links gezählt: <b>4, 3, 2, 4, 5, 4, 3, 2, 1</b>. Fund: die Stimmgabel mit „H. V.“.',
 '<b>Père Lachaise:</b> Den Wärter Lantier nach dem Grab der Truppe fragen und um eine Abreibung bitten. Jede der neun Platten zweimal anklicken; wichtig ist die neunte unten rechts. Fund: die Abreibung.'])
h2('Optional: Das Dorf Saint-Cloud')
steps(['Stadtplan, links unten: <b>Dorf Saint-Cloud</b>. Am Platz Anschlagbrett, Brunnen und Fensterläden ansehen, dann ins <b>Wirtshaus</b>.',
 'Die <b>Wirtin</b> fragen: „Wer ist der Junge am Tisch?“ Dann den <b>alten Maurer</b>: „Der Junge war Ihr Lehrling?“ Erst danach darf man die <b>Kreide</b> von der Schiefertafel nehmen.',
 'Die Kreide dem <b>Jungen</b> geben (oder ihn ansprechen). Auf der Zeichnung die <b>zwei Kreuze</b>, die <b>Figur rechts</b> und die <b>Sitzreihen</b> anklicken.',
 'Den Polier ansprechen: „Sehen Sie sich an, was er gezeichnet hat.“ Man erhält <b>Ménards Skizze</b>. Ertrag: Erkenntnis, Eintrag in der Mappe, ein Bonuswürfel, und ein zweiter, wenn man mit der Skizze das Kulissenlager der Villa betritt.'])
h2('Optional: Saint-Cloud, der Park bei Tag')
p('Freiwillig und ohne Zeitkosten, am Samstag bei Tag an der Parkmauer der Villa.')
steps(['<b>Hinein.</b> Entweder über die niedrige Stelle der <b>Mauer</b>, wenn der Gärtner beim Mittagessen ist, oder durch das <b>Tor</b>, wenn er einem gewogen ist und man ihn nach dem Park fragt.',
 '<b>Im Park.</b> Die <b>Wäscheleine</b> ansehen (sechs Gewänder, sieben Paar Klammern). Mit <b>Basile</b> reden: erst nach den Kostümen fragen, dann nach den Klammern. Er gibt den <b>Bootshaken</b>. Die <b>Sonnenuhr</b> wirft zwei Schatten.',
 '<b>Am Teich vor der Mauer.</b> Den Bootshaken mit dem Teich benutzen: ein nasses gelbes Abendkleid mit dem Wäschezeichen H. V. (1 Stabilität Verlust, eine Erkenntnis).',
 '<b>Das Kleid.</b> Entweder Basile zeigen (er erzählt vom Zimmer im ersten Stock) oder dem Teich zurückgeben (1 Stabilität zurück).',
 'Wer <b>Hélènes Kinderbild</b> hat, kann es dem Teich zeigen: 2 Stabilität und eine Erkenntnis.'])
h2('Optional: Saint-Cloud bei Tag und das Gitter am Seineufer')
steps(['<b>Saint-Cloud</b> (Stadtplan, links): Mit dem <b>Gärtner</b> reden (Bau ohne Fenster → 1924; Teich; Seineufer). Charme → er erlaubt den Schuppen; sonst nach dem zweiten Gespräch geht er zum Mittagessen.',
 'Im <b>Geräteschuppen</b>: <b>Gartenschere</b> und <b>Brecheisen</b>.',
 'Den <b>Pfad zur Seine</b> nehmen. <b>Gartenschere</b> auf die <b>Brombeerranken</b> (Animation) → darunter ein Gitter. <b>Brecheisen</b> auf das Gitter → es schwingt auf: Der Schmugglertunnel aus dem Weinkeller endet hier – die Tunnel-Flucht wird leichter.'])
n('Die Bauakte kann man in der Villa Colette geben (statt Luciens Mitgliedsbuch – sie vertraut einem dann ebenso), Rivière (Le Matin bringt den Skandal) oder Castel.')
h1('Kapitel 9 · Die Auffahrt')
bullets(['Am Portal fragt der Butler (Riedel) nach der Einladung. Möglichkeiten: <b>Lamberts Einladung</b> geben; besser: die Einladung über eine Flamme halten (Feuerzeug oder Streichhölzer des Chauffeurs), dann erscheint das Zeichen – diese Karte öffnet sofort; oder die <b>Theaterkarte 9/9</b> aus dem Zug geben.',
 'Der <b>Chauffeur</b> gibt Feuer (Streichhölzer) und verrät nach einem Gespräch (Morrow: Fachgespräch, sonst Charme) die <b>Hintertür durch die Küche</b>.'])
h1('Kapitel 10 · Der Empfang (ab 20:00)')
bullets(['Vautrin kommt die Treppe herab und begrüßt dich. Verborgenes erkennen: sein <b>Ring mit dem gelben Stein</b>.',
 'Im Salon das <b>Porträt Hélènes</b> mehrmals ansehen; mit Gästen reden (Brun, Rivière, Orlow, Ellery, Duclos, Castel).',
 'Um 20:45 kommen <b>Adler und Oberle</b>. In den Mänteln an der Garderobe steckt Adlers <b>Telegramm</b>. Wer es Adler vorhält, bekommt seinen Handel: <b>freies Geleit</b> gegen den Film (wichtig für Kapitel 13 und 14).',
 'Um 21:00 ruft der Gong zum Diner.'])
h1('Kapitel 11 · Das Diner (21:00–21:45)')
bullets(['Man sitzt an der vorderen Seite der Tafel. Zwei der wichtigen Gäste sitzen ausgelost direkt daneben, die übrigen gegenüber. <b>Ansprechen kann man nur Tischnachbarn und die Gäste unmittelbar gegenüber</b>; über die Tafel zu rufen wäre unhöflich.','<b>Programmheft</b> nehmen, den <b>Sitzplan</b> lesen (Verborgenes erkennen), die acht leeren Plätze der Schauspieler bemerken.',
 'Die Kellnerin ansprechen: <b>Colette</b> flüstert „Halb zwölf. Keller.“ – um halb zwölf nicht im Theater sein.',
 'Wer den Tisch verlässt, fällt auf (Aufmerksamkeit).'])
h2('Villa: die Rede nach dem Diner')
p('Beim Erkunden nach dem Diner bleibt die Uhr kurz vor halb elf stehen. Vautrins Rede beginnt erst, wenn man sich im Salon <b>aufs Sofa setzt</b> und sitzen bleibt. Vorher lässt sich jedes Zimmer in Ruhe ansehen.')
h1('Kapitel 12 · Die Villa erkunden (21:45–22:30)')
p('Nur der erste Besuch eines Raums kostet Zeit (2 Minuten), Zurückgehen ist frei. Gewöhnliche Handlungen (nehmen, benutzen, öffnen) kosten in diesem Kapitel keine Zeit mehr, nur einzelne längere Gespräche und Proben. Um 22:30 hält Vautrin im Salon seine Rede; dann folgt Kapitel 13. Wer fertig ist, benutzt im Salon das <b>Sofa</b> und bleibt bis zur Rede sitzen.')
table([['Ort','Was es dort gibt'],
 ['Galerie','Bild mit zwei Sonnen (Tuch vom Staffelei-Bild ziehen), Ikone, Zimmermannsbleistift „L. G.“ auf den Kisten.'],
 ['Bibliothek','Schublade im <b>Schreibtisch</b> am Kamin: <b>Haarnadel</b>. Kaminsims: <b>Kerze</b>. Hélènes <b>Tagebuch</b> (Bibliotheksnutzung beschleunigt). <b>Leiter-Rätsel:</b> Die Regale ansehen – ganz rechts am Ende der Schiene steht ein grüner Band. Die Leiter zweimal <b>schieben</b> (bis ans Ende der Schiene), dann <b>benutzen</b>: <b>Hélènes Textbuch</b> („Der Souffleur lässt das Buch nur los, wenn das Licht ausgeht.“).'],
 ['Arbeitszimmer','Tür mit der <b>Haarnadel</b> öffnen (Schließtechnik). Schreibtisch: <b>Brieföffner</b> und <b>Notizblock</b>. Sekretär: mit Schließtechnik oder Brieföffner (laut!) öffnen → <b>Telegramm</b> und <b>Probenplan</b>. Schublade: Grammophonnadel und Platte ohne Etikett → Nadel und Platte ins Grammophon: Hélène singt Cassildas Lied.'],
 ['Notizblock + Bleistift','Kombinieren: <b>Durchreibung</b> – „Textbuch bleibt im Souffleurkasten … Schlüssel zur Theatertür: Henri, linke Brusttasche“.'],
 ['Kerze + Streichhölzer','<b>Brennende Kerze</b>. Im Wintergarten über den <b>Teich</b> halten: Auf dem Grund glänzt der <b>Ehering</b>. In den Teich waten und ihn herausholen („S. à H. 1901“).'],
 ['Neue Ecken','Salon: <b>Flügel</b> spielen (Cassildas Lied), gelber Band im Regal · Halle: <b>Standuhr</b> öffnen (Verborgenes erkennen) – Strichlisten bis 23:30 · Speisesaal: im <b>Spiegel</b> sitzt ein dreizehnter Gast; rechts die Durchreiche zur Küche · Auffahrt: die <b>Limousine</b> (Fahrtenbuch „Gäste aus Carcosa“).'],
 ['Salon','Vautrin den Ehering zeigen (er verliert kurz die Fassung); Hélènes Tagebuch ist in Kapitel 14 der Schlüssel zum Ende „Hélène“. Rechts geht es in den <b>Speisesaal</b>.']],[38*mm,127*mm])
h2('Rätselkette: Palme – Standuhr – Flügel – Loge')
steps(['Salon: Die <b>Palme</b> nehmen/benutzen → in der Erde steckt das <b>Messingschlüsselchen</b>.',
 'Halle: Mit dem Schlüsselchen die <b>Standuhr</b> öffnen. Die Tür schwingt auf, das Pendel läuft wieder; dahinter die <b>letzte Notenseite</b> von „Cassildas Lied“.',
 'Salon: Den <b>Flügel</b> benutzen. Es öffnet sich die Klaviatur. Auf dem Notenblatt (unten „Notenblatt lesen“) stehen fünf Noten <b>H · A · D · E · S</b> und der Hinweis „Rückwärts, wie alles in Carcosa.“',
 'Also rückwärts spielen: <b>Es – E – D – A – H</b> (Es ist die schwarze Taste zwischen D und E). Der Deckel hebt sich: <b>Logenschlüssel</b>.',
 'Kapitel 14: Mit dem Logenschlüssel kommt man über die Tapetentür in die <b>Loge</b> – auch ohne Adlers Handel und an den Wachen vorbei.'])
h2('Wirtschaftsflügel, Obergeschoss und Keller')
p('Die linke Tür der Halle führt in die <b>Küche</b>. Mit <b>K</b> (oder „◈ Karte“ oben) öffnet sich in der Villa eine Übersichtskarte mit Erdgeschoss, Obergeschoss und Keller; besuchte Räume sind beschriftet.')
table([['Ort','Was es dort gibt'],
 ['Halle (Livree)','An der <b>Garderobe</b> hängt hinter den Pelzen eine grüne <b>Dienerlivree</b> – für Vivienne und Dr. Albers ein <b>Dienstmädchenkleid</b> (Garderobe nehmen). Benutzen = anziehen, aber nur in einem Raum <b>ohne Zeugen</b> (z. B. im Flur des Obergeschosses). Solange man sie trägt, liegt im Inventar die <b>eigene Kleidung</b>; Benutzen = zurück umziehen. Diener und Leibwächter stellen beim Betreten eines Raumes bis zu drei Fragen. Richtig ist: eingestellt von <b>Monsieur Riedel</b>, unterwegs <b>in die Küche</b>, Theatertüren schließen <b>um halb zwölf</b> (oder Überreden). Eine falsche Antwort kostet die Verkleidung und zwei Punkte Aufmerksamkeit. In der Villa steigt die Aufmerksamkeit nicht mehr, und der Koch gibt einem „neuen Diener“ den Kellerschlüssel ohne Probe.'],
 ['Küche','Bis 22:00 ist der <b>Koch</b> da und wirft Gäste hinaus (Gäste haben hier „nichts verloren“). Bleiben darf, wer die <b>Livree</b> trägt, ihm <b>Champagner</b> anbietet oder ihn mit einer guten Ausrede überredet (jede Figur hat ihre eigene). Ihm ein Glas <b>Champagner</b> geben lenkt ihn ab; <b>oder</b> im Salon am <b>Klingelzug</b> (rote Samtkordel zwischen Fenster und Regal) ziehen – dann muss der Koch hinauf, die Küche ist eine Weile leer (der Koch verrät das selbst, wenn man ihn nach dem Feierabend fragt); sonst Verborgen bleiben/Fingerfertigkeit. <b>Schlüsselbrett</b>: Kellerschlüssel „CAVE“. Acht unberührte Tabletts für die Schauspieler. Die <b>Wendeltreppe</b> führt hinunter in den Keller und hinauf ins Obergeschoss (erst ab Kapitel 12).'],
 ['Garage','Durch die linke Küchentür. <b>Kartentisch</b>: „Motoren um Mitternacht“. In Adlers Wagen der <b>Filmkoffer</b>: Streichholz/Feuerzeug darauf benutzen verbrennt die Probenfilme; Schere auf den Wagen = Zündkabel durch (Mechanische Reparaturen).'],
 ['Galerieflur (OG)','Das <b>verhängte Bild</b> abnehmen: Hochzeitsfoto, Schild „S. & H. · 14 · V · 1901“ (der Tresorcode!). Hinter der gelben Tür singt es.'],
 ['Vautrins Zimmer','Fotowand (eine Gestalt zu viel). <b>Nachttisch</b> öffnen: Schlüssel mit gelbem Band. <b>Bild am Kopfende</b>: Wandtresor – „Der Tag, an dem sie Ja sagte“ → <b>14 – 5 – 1</b> → <b>Totenschein</b>.'],
 ['Hélènes Zimmer','Mit dem gelben Schlüssel (oder Haarnadel). <b>Frisiertisch</b> öffnen (Verborgenes erkennen, mehrfach möglich – <b>mit Hélènes Tagebuch</b> im Gepäck klappt es sofort: „erst anheben, dann ziehen“) → <b>Hélènes Brief</b>: „Folge mir nicht.“ Er wirkt in der Loge wie das Tagebuch. Spiegel aufdecken und Klavier spielen kosten Stabilität.'],
 ['Gästezimmer / Bad','Madame Duclos’ Briefe „Bald, Henri. Am Samstag.“ · Die Wanne ohne Boden, der Spiegel: „Folge ihm nicht.“'],
 ['Dachboden','Leiter am Flurende. Werkzeugtaschen „L. ROUX“; die <b>Bauzeichnungen</b> zeigen Sicherungsraum, Falltür und den Tunnel hinter dem Weinkeller.'],
 ['Kellergang','Türen: Probebühne (Regiebuch: „Er kam von selbst“), <b>Kulissenlager</b>, <b>Sicherungsraum</b>, Weinkeller (Gitter: Kellerschlüssel, Haarnadel oder von innen), Gang zur Unterbühne.'],
 ['Kulissenlager+','Die <b>Requisitentruhe</b> öffnen: Programmheft von 1896. Den <b>Seilzug</b> neben der Leiter benutzen: Die Thronsaal-Leinwand rollt sich hoch, dahinter eine Nische mit Luciens Werkzeugtasche → <b>Kneifzange</b> (schneidet die Bombendrähte genauso wie die Schminkschere) und sein Zettel für Colette.'],
 ['Salon (Kaminrosette)','Hélènes <b>Porträt</b> zweimal ansehen: Sie blickt auf die linke Rosette am Kaminsims. Dann den <b>Kamin</b> drücken oder benutzen → Fach mit Riechsalz und Hélènes Zettel („Nimm ihm das Buch“).'],
 ['Bibliothek (Kaminuhr)','Die <b>Kaminuhr</b> benutzen und auf <b>zehn vor zwölf</b> stellen (die Stunde des Fremden) → Notiz über die Hauptsicherung K5.'],
 ['Galerie (Parkett)','Aus dem <b>Fenster</b> sehen – beim Zurücktreten knarrt das Parkett. Inschrift am Diptychon: „dem Licht zu Füßen“. <b>Brieföffner</b>, Brecheisen oder Schere auf das <b>Parkett</b> benutzen → Riechsalz und Hélènes Zettel („Neun Schritte von der Tür bis zur Bühne“).'],
 ['Kulissenlager','Zwei tote Bühnenarbeiter: Lucien sitzt vor den Kisten, Jacques liegt auf dem Boden. Lucien Roux’ Jacke durchsuchen → <b>Mitgliedsbuch</b> mit Foto: Colettes Bruder. Das Buch Colette <b>geben</b> → sie vertraut dir sofort (leichteres Überreden bei Louis).']],[38*mm,127*mm])
h2('Wortgefecht und Zitat-Duell')
steps(['<b>Wintergarten – Anatole Brun:</b> Nach dem ersten Gespräch bietet er ein <b>Wortgefecht</b> an. Er spottet, man antwortet. Drei Treffer gewinnen, zwei Fehler verlieren. Wer verliert, lernt die richtige Antwort – beim nächsten Mal steht sie zur Wahl.',
 'Die Paare: Rahmen → „Und Sie wie jemand, der sie nach dem Preis malt.“ · englischer Sommer → „Immerhin regnet es bei mir nicht ins Atelier.“ · Pinselstrich ohne Farbe → „Dafür trocknen sie schneller als Ihre.“ · Teich klüger → „Dann sollten Sie aufhören, mit ihm zu reden.“ · Hunde mit Gespür für Farbe → „Kein Wunder, dass Sie sie so gern malen.“ · Paris war schöner → „Paris war auch schöner, bevor Sie es gezeichnet haben.“',
 'Sieg: Brun verrät, dass auf dem Grund des Teichs etwas Goldenes liegt (Hinweis auf den Ehering), Stabilität +2.',
 '<b>Salon – Vautrin:</b> Wer die Seiten gelesen hat, kann ihn mit dem Stück ansprechen. Er beginnt, man vollendet: „… die Zwillingssonnen sinken in den See.“ · „… doch seltsamer noch ist das verlorene Carcosa.“ · „Ich trage keine Maske.“ Zwei richtige Antworten: erste Reihe und ein Hinweis auf 23:50.'])
h2('Optional: Vautrins Rückblick (Villa, nach Hélènes Abend)')
p('Nur wer Hélènes Abend von 1922 gespielt hat. Kostet keine Zeit, hat keine Sackgasse, das Inventar kommt am Ende zurück.')
steps(['Im <b>Arbeitszimmer</b> den <b>Schreibtisch ansehen</b> → „Den Trauerflor aufheben“. Man spielt Sébastien Vautrin.',
 '<b>Wintergarten, 5. August 1922</b>: Den <b>Teich</b> ansehen. Auf dem Rand <b>Pantoffeln</b>, <b>Haarnadel</b> und <b>gelbes Buch</b> anklicken.',
 '<b>Louvre, Dezember 1922</b>: Mit der <b>Kopistin</b> reden. Auf der Vorzeichnung das <b>Boot</b>, den <b>Himmel über den Türmen</b> und die <b>Ecke unten rechts</b> anklicken.',
 '<b>Gartensaal, März 1923</b>: Die <b>Kreidelinien</b> benutzen und eine Zahl nennen (Neunundneunzig oder Hundert). Vautrin stellt den ersten Stuhl, danach ist man zurück im Jahr 1925.',
 'Ertrag: Erkenntnis, Eintrag in der Mappe, ein Bonuswürfel. Danach gibt es bei <b>Vautrin</b> den Satz „Das Boot auf Ihrem Bild ist nicht leer, nicht wahr?“ für einen weiteren Bonuswürfel.'])
h1('Kapitel 13 · Der Wintergarten (22:40–23:00)')
bullets(['Madame Duclos steht im Teich und wird herausgeholt. Mit ihr reden: Um 23:50 erscheint der Fremde, und der <b>Souffleur lässt das Buch nur los, wenn das Licht ausgeht</b>.',
 'Adler (falls in Kapitel 10 der Handel steht) verrät den Fluchtweg und lässt dich später in die <b>Loge</b>.',
 '<b>Garderobe</b> (über den Theatergang hinter der Halle): Halbmaske, <b>Seidentuch</b> (Augenbinde), <b>Schminkschere</b> am Schminktisch. Im dunklen neunten Spiegel an der rechten Seitenwand steht der Narr.',
 '<b>Unterbühne</b> (Wendeltreppe im Gang): Hat man im Diner mit Colette gesprochen, trifft man sie hier an der Bombe – „Ich halte mich raus“ macht sie zur Verbündeten. Den <b>Zettel am Balken</b> (Sicherungsplan von L. G.) nehmen. Die Kiste ist die Bombe (Zündung 0:15). Rechts geht es in den Kellergang.',
 '<b>Sicherungsraum</b> (Kellergang, Tür mit Warnschild): hier sitzt jetzt der Hauptsicherungskasten.',
 '<b>Weinkeller</b> (Eisentür): Das Rollregal wegschieben → <b>Schmugglertunnel</b> zur Seine.',
 'Henri an der Theatertür: mit der Durchreibung und Überreden bekommt man den <b>Theaterschlüssel</b> (Ausgang nach 23:30). <b>Eigene Wege:</b> Jede Figur hat eine besondere Frage (Morrow: wo er gedient hat · Marchand: Charme · Albers: das Zittern seiner Hände · Ashby: ihn zeichnen · Hale: die lateinische Inschrift) – sie bringt den Schlüssel sofort. Oder Henri Luciens <b>Mitgliedsbuch</b> geben.'])
h1('Kapitel 14 · Die Aufführung (23:00–0:15)')
p('<b>Zeit in Takten:</b> Umsehen kostet nichts, Handlungen füllen einen Takt, ein Takt sind fünf Minuten. Links oben stehen Akt, Takte und – wenn man von ihr weiß – die Zeit bis zur Bombe.')
p('<b>Erster Akt</b> 23:00 (6 Takte) · <b>Zweiter Akt</b> 23:30, Türen verriegelt, See von Hali (4 Takte) · <b>letzte Szene</b> 23:50, Maskenball, der Fremde (2 Takte) · <b>Schlussakt</b> ab 0:00, das Tor steht offen (höchstens 3 Takte) · 0:15 zündet die Bombe. Stockt das Stück (Gegenlied, Kamerabrand, Ehering), verschieben sich die Akte nach hinten – die Bombe nicht. Mit dem Seidentuch (Benutzen) verliert man weniger Stabilität. Solange das Licht brennt, kann man nicht einfach zur Bühne laufen – erst im Dunkeln erreicht man Souffleurkasten und Bühne. Den eigenen Platz benutzen = hinsetzen und zusehen.')
h2('Die Bombe entschärfen (sonst um 0:15 Ende 2)')
steps(['Ab 23:15 hockt <b>Petit Louis</b> neben der Kiste und springt mit dem Messer auf. Wege, ihn zu entwaffnen: <b>Luciens Mitgliedsbuch</b> zeigen (wirkt sofort) · „Colette will nicht, dass du hier stirbst“ (Überreden, leichter mit Colettes Vertrauen) · <b>eigener Weg jeder Figur</b>: Morrow Faustkampf, Marchand singt „Le Temps des cerises“, Albers verbindet seine Hand, Ashby zeichnet ihn, Hale erzählt vom Mai 1871. Vorher helfen „Du hast Angst. Ich auch.“, „Wer sitzt da oben?“ und der Flachmann. Lügen („Polizei!“) lässt ihn fliehen. Hat man sein Vertrauen gewonnen, kann man ihn bitten zu <b>bleiben</b>: Er hält die Lampe und verrät Colettes Merksatz „Grün zuerst, Schwarz zuletzt“.',
 'Alternative: den <b>Leibwächtern</b> in der Halle von der Bombe erzählen – sie räumen die Kiste weg (Louis wird gefasst, Vautrins Leute behalten dich im Auge).',
 'Kiste öffnen, die <b>Karte im Deckel</b> nehmen, mit der <b>Schminkschere</b> die Drähte schneiden.'])
box('Karte: „Nie zuerst den roten. Der schwarze kommt immer zuletzt. Grün vor Gelb. Rot gleich nach Gelb.“ → Schwarz ist Nummer 4. Rot kann nicht 1 sein, Gelb auch nicht (Grün muss davor). Also <b>Grün 1</b>, dann Gelb, direkt danach Rot: <b>Grün – Gelb – Rot – Schwarz</b>. Jeder Fehler stellt den Wecker 10 Minuten vor.')
h2('Das beste Ende: Licht aus, Manuskript verbrennen')
steps(['Vor der <b>Theatertür</b> im Theatergang reicht ein Diener jedem Gast eine Halbmaske (lehnt man ab, nimmt er sie zurück – eine zweite liegt in der Garderobe). Sie <b>aufsetzen</b> (oder später im Inventar benutzen), dann im Theatersaal und im ersten Akt die Bühne benutzen: Mit Maske gleitet man unbemerkt durch die Falltür in die Unterbühne (oder gleich unten bleiben). Mit „Schau an“ → Bühne sieht man das Stück durchs Opernglas aus der Nähe, je Akt ein eigenes Bild.',
 'Ein Feuer bereithalten (Feuerzeug, Streichhölzer oder brennende Kerze).',
 'In den <b>Sicherungsraum</b> am Kellergang gehen, den <b>Sicherungskasten</b> öffnen und, sobald das Stück läuft, die Bühnensicherung herausdrehen.',
 'Sofort <b>„Hinter die Kohlenkisten“</b> wählen: Der Souffleur kommt mit einem Streichholz herein, findet die Sicherung nicht und wühlt in den Kisten. Bleibt man stehen, packt er zu – dann helfen Faustkampf (Morrow), die Livree („Der Koch schickt mich“), Ausweichen oder der eigene Weg der Figur.',
 'Zurück durch den Kellergang in die <b>Unterbühne</b>.',
 'Die <b>Leiter</b> hinauf: Im dunklen Souffleurkasten liegt das Manuskript → <b>Verbrennen</b>. Dann fliehen (Tunnel oder Adlers Wagen).'])
box('Sicherungen, von links: (1) Halle ganz links → 1. (2) Bühne und Saal nebeneinander, Bühne links. (4) Küche direkt links neben der Garage. (5) Garage nicht ganz rechts. (3) Obergeschoss nicht neben Bühne oder Saal. (6) Küche höher als Bühne.<br/>Probiert man Bühne/Saal auf 2/3, bleiben 4–6: Küche 4, Garage 5, Obergeschoss 6 – alles erfüllt. Andere Lagen scheitern an (3), (5) oder (6). → <b>1 Halle · 2 Bühne · 3 Saal · 4 Küche · 5 Garage · 6 Obergeschoss</b>. Die Bühnensicherung ist die <b>zweite</b>. Der Hauptschalter ist verplombt.')
h2('Weitere Möglichkeiten im Saal')
bullets(['<b>Kamera anzünden</b> (Feuer auf die Kamera, Glück): Der Nitrofilm brennt, das Stück stockt 15 Minuten, die Wachen verlassen die Loge.',
 
 '<b>Loge</b>: nur über Adlers Fürsprache oder nach dem Kamerabrand. Vautrin erst den <b>Ehering</b>, dann <b>Hélènes Tagebuch</b> oder <b>Hélènes Brief</b> zeigen → er lässt selbst den Vorhang fallen (Ende 3).',
 'Saal verlassen: bis 23:30 frei; danach nur mit Henris Schlüssel, als Morrow mit Gewalt oder durch die Falltür.'])
h2('Das andere Lied (neues Finale)')
steps(['In den Sitzreihen <b>Platz nehmen</b> (+10 % auf die Probe), dann <b>Cassilda ansprechen</b>. Jede Figur hat ihr eigenes Gegenmittel: Hale Horaz auf Latein (50), Marchand Chanson (80), Morrow „Tipperary“ (50), Albers führt ihren Atem (60), Ashby nennt die wahren Farben (70).',
 'Pro Akt gibt es <b>eine</b> Gelegenheit, für Marchand zwei. Jeder Erfolg lässt die Kulisse aufflackern, gibt Stabilität zurück, hält das Stück auf und macht den nächsten Versuch um 10 % leichter. Während des Maskenballs (letzte Szene des zweiten Akts) ist er um 15 %, im Schlussakt um 10 % schwerer.',
 'Nach dem <b>dritten Erfolg</b> – oder nach dem zweiten, wenn er im <b>Schlussakt</b> gelingt – hört Cassilda auf: „Weitermachen, bis zum Ende“ wählen. Danach fliehen (Ende 8).'])
h1('Kapitel 15 · Schlussakt · Das Tor')
bullets(['Nach der Demaskierung ist noch nicht Schluss. Es bleiben höchstens drei Takte: noch ein <b>Lied</b>, <b>Licht aus</b> und das Manuskript, oder der <b>Tunnel</b>.',
 'Ist die Bombe scharf, schließt sie um 0:15 das Tor – mit allen, die noch da sind (Ende 2). Ist sie entschärft und niemand hält das Stück auf, folgt Ende 4. Auch wer durch den Tunnel flieht, während das Tor offen steht, entkommt dem nicht.',
 'Wer vor 0:15 mit einem guten Ende entkommt, ohne die Bombe zu entschärfen: Sie zerreißt dann ein leeres Theater.'])
h2('Schlussakt: der eigene Ort')
p('Wer im Saal ist und hinsieht, wenn der Fremde die Maske abnimmt, steht für einen Augenblick an seinem eigenen Ort: Hale im Antiquariat, Marchand in der Garderobe, Morrow auf der Straße nach Poperinge, Albers in Saal 4, Ashby im Atelier. Das kostet keine Zeit, und man kommt immer in den Saal zurück.')
steps(['Das Angebot <b>ansehen</b> (Lesepult, Solange, Ambulanz, Bett drei, mittlere Leinwand) und dann <b>benutzen</b>.',
 '<b>Bester Weg:</b> den eigenen Gegenstand einsetzen (Lupe, Riechfläschchen, Messer, Stethoskop, Skizzenbuch). Man sieht, dass alles Kulisse ist: 3 Stabilität, ein Bonuswürfel, eine Erkenntnis und ein eigener Absatz im guten Ende.',
 '<b>Ablehnen:</b> Stabilitätswurf. Gelungen 1 Stabilität zurück, misslungen 1W3 Verlust.',
 '<b>Annehmen:</b> 1W6 Stabilität Verlust.'])
h1('Kapitel 16 · Der Morgen danach')
p('Vor fast jedem Ende fragt das Spiel, ob man den Morgen danach erleben möchte. Wer Ja sagt, steht noch einmal als Figur an einem Ort, der zu diesem Ende gehört, kann sich umsehen und mit den Anwesenden reden. Es kostet nichts und ändert nichts mehr: Das Ende ist dasselbe, es folgt, sobald man den Ort verlässt, und vorher fragt das Spiel nach. Kein Nachspiel haben Ende 2 und Ende 1, wenn die Bombe noch scharf war.')
steps(['<b>Enden 1, 3, 6 und 8, Auffahrt der Villa:</b> mit Inspecteur Lavergne reden (drei Fragen; er erwähnt die Gäste, die man gewarnt hat), bei Ende 3 und 8 steht auch Vautrin an der Treppe. Durch das Tor gehen.',
 '<b>Ende 5, Gare Montparnasse:</b> beim Zeitungsjungen den Matin kaufen und im Inventar ansehen, dann in die Bahnhofshalle.',
 '<b>Ende 7, Reform Club:</b> mit Pembroke reden und ihm das Manuskript geben, dann zur Tür rechts.',
 '<b>Ende 4, Seineufer:</b> Wasser, Kahn und Gitter ansehen, dann den Weg hinauf.',
 '<b>Ende 9, Wintergarten:</b> Rose, Fußspuren und Steinbank ansehen, dann durch die Tür zum Park.'])
h1('Kapitel 17 · Carcosa')
p('Wer im Souffleurkasten das Manuskript <b>im Dunkeln liest</b> und die Willenskraft-Probe verliert, erwacht am See von Carcosa. Wer die Probe besteht, kann jetzt trotzdem <b>„Weiterlesen“</b> wählen und kommt ebenso dorthin. Wer alle fünf eigenen Enden gesehen hat, erreicht das Kapitel auch über „✦ Der zweite Akt ✦“ im Titelmenü.')
steps(['<b>See:</b> Mit dem Fährmann reden und eine Erinnerung als Lohn wählen. Welche, ändert später nur eine Antwort des Königs. Dann die Treppe in die Stadt.',
 '<b>Straße der Masken:</b> Die Auslage benutzen und etwas eintauschen (einen Gegenstand oder das eigene Spiegelbild) für eine <b>weiße Maske</b>. Wer schon eine aus der Villa hat, braucht keine.',
 '<b>Dunkle Tür:</b> Hineingehen führt wieder hinaus. Die Turmuhr läuft rückwärts: das Verb <b>Schließe</b> auf die Tür anwenden.',
 '<b>Galerie der fünf Spiegel:</b> Die Spiegel berühren (Benutze) in der Reihenfolge <b>fünf, vier, drei, zwei, eins</b>. Das Kind im ersten Spiegel singt das Wiegenlied vor und reicht, falls man es noch nicht hat, das Kinderbild.',
 '<b>Ballsaal</b> (Treppe in der Straße, nur mit Maske): Genau eine Tänzerin wirft einen <b>Schatten</b>; welche, wechselt von Spiel zu Spiel (Parkett ansehen). Sie ansprechen, das <b>Kinderbild zeigen</b> und das <b>Wiegenlied summen</b>. Drei falsche Masken ansprechen wirft einen auf die Straße.',
 '<b>Zum König:</b> Mit Hélène öffnet sich in der Galerie die Tür mit der Krone. Im Wortduell genügen zwei von drei Runden: (1) ihr Name oder das Kinderbild, (2) „Ich merke, dass es fehlt.“, (3) das Manuskript aufschlagen oder Hélène das Lied zu Ende singen lassen. Jede Runde hat außerdem einen Würfelweg.',
 '<b>Heimweg:</b> Durch das schwarze Becken zum See, dort mit dem Fährmann reden. Gewonnen: Ende „Der dritte Akt“. Verloren: Ende 4.'])
h1('Zusätze: Schlüsse, Seiten, Träume, Verfolgung')
p('<b>Hélènes Abend (Zwischenspiel).</b> Mit <b>Hélènes Tagebuch</b> (Bibliothek) im Gepäck in Hélènes Zimmer den <b>Spiegel benutzen</b> und näher treten. Man spielt Hélène am 5. August 1922 durch die Villa von damals. Sobald die Treppe trägt, steht das Haus offen: Man kann frei hin und her, auch wieder hinauf, und von der Halle durch die <b>Anrichtetür</b> in den Speisesaal, von dort in die Galerie und weiter in die Bibliothek. Dazu kommen Salon, Küche (Tür links in der Halle), Gartensaal (durch die Küche), Arbeitszimmer (links aus der Bibliothek) und Sébastiens Schlafzimmer (erste Tür im Flur oben). Der Teich sagt, was noch fehlt. Je weiter der Abend geht, desto öfter schlägt das Haus in seine zweite Fassung um. Die Uhr läuft währenddessen nicht weiter.')
bullets(['<b>Ihr Zimmer:</b> <b>Haarnadeln nehmen</b>. Am <b>Frisiertisch</b> das Tagebuch schreiben und den Brief beginnen, mit den Nadeln die <b>Schublade</b> öffnen und den Brief hineinlegen. Am Klavier das <b>Notenheft</b> benutzen (letzte Seite). Dann den <b>Spiegel benutzen</b> (verhängen), das <b>Buch vom Bett nehmen</b> und durch die <b>Tür</b>.',
 '<b>Flur:</b> Die Treppe führt zurück in den Flur, so oft man sie nimmt. Erst das <b>Hochzeitsfoto ansehen</b> (zwischen Bad und Wäschekammer), dann trägt die <b>Treppe</b>.',
 '<b>Halle:</b> Mit <b>Riedel reden</b> und den Uhrenschlüssel erbitten. <b>Standuhr benutzen</b>: Die Notenseite kommt hinter das Pendel. Danach durch die <b>Salontür</b> in den Salon und dort die <b>Kentiapalme benutzen</b>: Der Schlüssel wandert in die Erde. Durch den <b>Bogengang</b> in die Bibliothek.',
 '<b>Bibliothek:</b> Mit <b>Sébastien reden</b> (zwei Sätze versuchen, dann die Hand auf die Schulter). <b>Rose vom Kaminsims nehmen</b>, dann den <b>Beistelltisch benutzen</b>: Das Tagebuch liegt mit der Rose bei seiner Lampe. Wer mag, legt die letzte Haarnadel in die Schublade des Tischs. Zurück in die Halle.',
 '<b>Schlüssel zum Wintergarten:</b> Am <b>Teich</b> (durch den Salon) merkt Hélène, dass die Tür zum Haus offen steht. In der Küche das <b>Schlüsselbrett ansehen</b>: Der Schlüssel liegt in Sébastiens Schreibtisch. Im Arbeitszimmer die <b>Schublade öffnen</b> (zu). Oben in Sébastiens Schlafzimmer die <b>Weste nehmen</b> (Schlüsselchen von der Uhrkette). Zurück zur Schublade: Schlüssel zum Wintergarten und eine Quittung. Die Quittung kann man im <b>Küchenherd</b> verbrennen (keine Pflicht).',
 '<b>Wintergarten:</b> „Zurück ins Haus“ mit dem Schlüssel benutzen und <b>abschließen</b>, danach den <b>Teich benutzen</b>.',
 '<b>Ohne Pflicht:</b> Im Salon den <b>Flügel benutzen</b> und das Wiegenlied wählen, dann schweigt das Haus eine Weile. Im Speisesaal das Glas umdrehen, in der Galerie das Porträt berühren, im Gartensaal die Wand zwischen den Fenstern ansehen, in der Küche eine Aprikose nehmen.'])
p('Zurück im Jahr 1925 gibt es eine Haarnadel, einen Bonuswürfel, eine Erkenntnis und eine Notiz mit den Verstecken (Standuhr, Palme); der Brief im Frisiertisch lässt sich danach ohne Probe holen.')
p('<b>Die Reise zählt am Schluss.</b> Jedes Ende bekommt den Abschnitt „Was von der Reise bleibt“: Finchs Maske, das Leuchtfeuer von Kervys, der Knopf für den Mann im Zug, die Zahl der gezogenen Schlüsse, die Träume und die gelesenen Seiten verändern ihn. Wer mindestens einen Traum bestanden hat, sieht im zweiten Akt der Aufführung das Wesen aus seinem letzten bestandenen Traum im Mittelgang stehen und bekommt dafür <b>einen Bonuswürfel</b> (ab vier bestandenen Träumen zwei). Wer nur gefangen wurde, verliert dort 2 Stabilität.')
h2('Schlüsse ziehen in der Mappe')
p('In der Mappe (Taste N) lassen sich zwei Hinweise anklicken. Gehören sie zusammen, zieht die Figur daraus einen <b>Schluss</b>: Er steht danach als eigene Notiz in der Mappe und bringt einen Bonuswürfel. Oben rechts zählt die Mappe mit. Falsche Paare kosten nichts.')
table([['Schluss','Hinweis 1','Hinweis 2'],
 ['Der Neunte','Brun: neun Schauspieler (oder Theaterzettel)','Gagen für acht (oder acht Tabletts)'],
 ['Das Licht','Polizeibericht 1896 (oder Anselme Roche)','Hauptsicherung K5 (oder Bauzeichnungen)'],
 ['Hélène','Totenschein (oder Hélènes Brief)','Vautrin spricht nachts am Teich'],
 ['Die hundertste Maske','Finchs Auftragsbuch','Totenmaske als Form'],
 ['Castel','Drei verschwundene Arbeiter','Bauakte (oder gestoppte Vermisstenakte)'],
 ['Colette','Kellnerin beobachtet Castel (oder „Halb zwölf. Keller.“)','Drohbriefe (oder Werkzeugtaschen)'],
 ['Adler','Verlag: Konrad Adler','Telegramm nach Berlin'],
 ['Der Abend von 1896','Das Diner wiederholt das Menü','Requisitentruhe, Figaro oder Katalog 1896'],
 ['Schlaflos','Pembroke schläft nicht','„Sie schläft nicht mehr“'],
 ['Das Wiegenlied','Bretonisches Wiegenlied (Nanig)','Cassildas Lied ohne letzte Seite'],
 ['Platz 9','Koffer des summenden Mannes (oder Theaterkarte)','Die neunte Rolle'],
 ['Das Zeichen','Henrys Handfläche','Zeichen in den Halbmasken'],
 ['Abgeholt','„Der Leihende trägt Gelb“','Päckchen in gelbem Tuch'],
 ['Halb zwölf','Strichlisten in der Standuhr','Türen schließen um 23:30']],[34*mm,62*mm,62*mm])
p('<b>Neue Fragen:</b> Sechs Schlüsse lassen sich jemandem ins Gesicht sagen. Die Person ansprechen, die Frage steht dann ganz oben: Vautrin (Hélène), Castel, Colette (danach vertraut sie dir), Adler, Riedel (Der Abend von 1896) und Oberle (Das Licht). Das geht bis zum Beginn der Aufführung.')
h2('Sieben versteckte Seiten des Stücks')
p('An sieben Orten liegt ein gelbliches Blatt sichtbar im Bild. Nehmen legt es zu den <b>Seiten des Stücks</b> im Inventar; dort <b>benutzen</b> heißt lesen. Jede gelesene Seite kostet 2 Stabilität und lässt die verstörte Welt früher aufblitzen. Bei der 1., 3., 5. und 7. Seite gibt es einen Bonuswürfel.')
bullets(['London: Blackwell’s in Oxford, am Boden links.','Überfahrt: Laderaum, rechts bei den Kisten.','Kervys: Kapelle, links am Boden.','Paris: Hinterzimmer des Buchladens, rechts.','Paris: Zimmer in der Rue de la Gaîté, rechts.','Villa: Garderobe, links.','Villa: Probebühne im Keller, links.'])
p('<b>Das Stück liest mit.</b> Je mehr man vom Stück gelesen hat (Henrys Übersetzung, die abgeschriebenen Seiten, die sieben losen Blätter), desto öfter liegt in einem Raum etwas Gelbes, das nicht dorthin gehört: ein Band, eine bleiche Maske, eine Rose, ein Handschuh. Ansehen lässt es verschwinden und kostet nichts; beim fünften Mal gibt es einen Bonuswürfel. Ab zwei gelesenen Stücken rutscht Gesprächspartnern außerdem ab und zu eine Zeile des Stücks heraus, umso öfter, je mehr man gelesen hat. Auch das kostet nichts.')
h2('Der falsche Gast und das Warnen')
p('Nach dem Diner haben drei Gäste mehr zu sagen: <b>Brun</b> (Wintergarten), <b>Orlow</b> (Galerie) und <b>Rivière</b> (Halle, neben der Standuhr). Jeder beantwortet drei Fragen; „Auf ein Wort.“ führt zum bisherigen Gespräch. Nichts davon ist Pflicht, und nichts davon kostet Spielzeit.')
bullets(['<b>Der falsche Gast:</b> Einer der drei ist bei jedem Spiel neu ausgelost nicht mehr er selbst. Eine seiner Antworten kann nicht stimmen: Entweder hat ihn Madame Vautrin „im Frühjahr selbst eingeladen“ (sie ist seit 1922 tot), oder es gab beim Diner „Karpfen“ und die Schauspieler haben mitgegessen (es gab Austern und Fasan, acht Stühle blieben leer). <b>Zur Rede stellen</b> und genau diesen Satz wählen: zwei Bonuswürfel, und er fehlt später im Dunkeln. Ein falscher Vorwurf kostet nichts.',
 '<b>Warnen</b> braucht ein Beweisstück im Inventar: Brun den Ehering, das Tagebuch oder Hélènes Brief · Rivière Telegramm, Probenplan, Sicherungsplan oder Durchreibung · Orlow Totenschein, Hélènes Brief oder Tagebuch. Ein echter Gast verlässt die Villa (ein Bonuswürfel, sein Platz im Theater bleibt leer, der Nachsatz am Ende erzählt von ihm).',
 'Warnt man den falschen Gast, richtet er es Vautrin aus (Aufmerksamkeit +1). Damit hat er sich aber verraten und lässt sich sofort zur Rede stellen.',
 'Wer ihn nicht stellt, trifft ihn auf der Leiter zum Souffleurkasten: eine Probe auf Stabilität, bei Misserfolg 3 Stabilität. Es geht in jedem Fall weiter.'])
h2('Eigene Wege der fünf Figuren')
bullets(['<b>Morrow</b> hebelt in London Pembrokes Schreibtisch auf, statt den Schlüssel zu suchen.','<b>Albers</b> beruhigt Finch im Laderaum sicher, ohne Probe.','<b>Marchand</b> spielt bei Collins eine Ohnmacht und nimmt den Kabinenschlüssel vom Brett.','<b>Hale</b> ordnet das Regal im Buchladen aus dem Kopf, ohne Schieberätsel.','<b>Ashby</b> erkennt in der Kapelle von Kervys an Staub und Lack, welches Votivschiff angefasst wurde.'])
p('<b>Der eigene Gegenstand.</b> Jede Figur trägt von Anfang an einen Gegenstand, den nur sie hat: Hale die <b>Leselupe</b>, Marchand das <b>Riechfläschchen</b>, Morrow das <b>Taschenmesser</b>, Albers das <b>Stethoskop</b>, Ashby das <b>Skizzenbuch</b>. „Benutze“ im Inventar öffnet ein Menü: „Wofür taugt das?“ beschreibt die passende Stelle, an der richtigen Stelle erscheint „Hier anwenden“ und löst den eigenen Weg aus. Man kann den Gegenstand dort auch direkt mit der Stelle benutzen (Lupe mit der Lücke im Regal, Riechfläschchen mit Collins, Messer mit dem Schreibtisch, Stethoskop mit Finch, Skizzenbuch mit den Votivschiffen). Die dritte Zeile im Menü ist eine kleine Hilfe: Hale findet lose Blätter im Raum, Albers liest die eigene Stabilität ab, Ashby hebt für einige Sekunden alle anklickbaren Stellen hervor.')
p('<b>Karte von 1922.</b> In Hélènes Abend und in Vautrins Rückblick (Teich, Gartensaal) zeigt die Taste K oder das Menü den Grundriss der Villa bei Tag, mit dem Gartensaal anstelle des Theaters.')
h2('Zwei Handrätsel')
steps(['<b>Zerrissene Fotografie</b> (Henrys Wohnung): Die Fetzen liegen am Boden rechts. Im Inventar benutzen, dann je zwei Stücke anklicken, um sie zu tauschen, bis das Bild von 1908 stimmt.','<b>Séance</b> (Hélènes Zimmer): Die Planchette liegt beim Frisiertisch am Boden. Im Inventar benutzen und auf der Tafel <b>H E L E N E</b> anklicken. Die Antwort schreibt die Planchette von selbst: „Nicht ich singe dort.“'])
h2('Verfolgung im Kulissenlager')
p('Wer den sitzenden toten Arbeiter ansieht, weckt einen der <b>Blassen</b>. Er kommt von links und verfolgt dich. Drei Auswege:')
bullets(['Unten am Bildrand an ihm vorbeilaufen und die <b>Tür zum Kellergang</b> benutzen: ein Bonuswürfel.','Ihn <b>ansprechen</b> und <b>„Théo? Théo Marchal?“</b> wählen (geht nur, wer die Namen aus der Rotonde oder Théos Brief kennt): Er kommt kurz zu sich und verrät, dass „er“ zehn vor zwölf kommt und es dann nicht hell sein darf. Bonuswürfel und 2 Stabilität.','Packt er dich, kostet das 1W4+3 Stabilität, und du wachst im Kellergang auf.'])
h2('Träume auf der Reise')
p('Auch unterwegs kann man schlafen. Jeder Traum ist einmalig und freiwillig, bis auf den im Zug. Die Wesen verfolgen dich von selbst; unten am Bildrand kommt man an ihnen vorbei. Wer gepackt wird, verliert 2W4+2 Stabilität und sieht danach die verstörte Welt früher.')
steps(['<b>Kervys, das Watt.</b> Im Gasthof das <b>Schrankbett</b> benutzen (sobald man im Dorf etwas herausgefunden hat). Im Traum aus dem <b>Tang</b> vorn links die <b>Scherbe</b> nehmen und mit dem <b>Schrankbett</b> benutzen. Freiwillig: den <b>Wattgänger</b> ansprechen und in seine Laterne sehen (−3 Stabilität, Bonuswürfel, und ein Hinweis auf das braune Votivschiff). Ihm die Scherbe hinhalten lässt ihn neun Sekunden stillstehen. <b>Zweite Etappe:</b> Nach dem Schnitt kommt die Flut, das Bett treibt. Das <b>Tau</b> vom Wrack links hinten nehmen und mit dem Schrankbett benutzen.',
 '<b>Nachtzug, der Wagen ohne Ende.</b> Kommt von selbst, wenn die Figur vor Chartres einschläft. Den <b>Koffer</b> auf der Ablage links öffnen: ein Fahrschein nach Carcosa. Die Notbremse rechts geht nur „für Reisende ohne gültigen Fahrschein“. Also den Fahrschein dem <b>Schaffner geben</b> (er locht ihn und bleibt fünf Sekunden stehen), dann schnell die <b>Notbremse ziehen</b>. <b>Zweite Etappe:</b> Der Zug hält in Carcosa. Nicht durch die Türen gehen (−2 Stabilität). Den <b>gelochten Fahrschein</b> mit dem <b>Fenster</b> benutzen und durch das Loch sehen. Folge im Wachen: Die Theaterkarte hat ein Loch, und Riedel an der Auffahrt bemerkt es (Bonuswürfel).',
 '<b>Paris, der Saal der Namen.</b> In einem Zimmer der Rue de la Gaîté das <b>Bett benutzen</b> und „hinlegen“ wählen. Im Traum vom <b>Pult</b> links einen Zettel nehmen, mit der <b>Lade mit dem gelben Rand</b> benutzen, dann die Lade öffnen. Das geht nur, wenn der <b>Wäscher</b> weit genug weg ist: zur einen Seite locken, unten vorbeilaufen. <b>Zweite Etappe:</b> In der Lade liegt das Kostüm, am Griff steht „DER NEUNTE“. Den <b>Federhalter</b> vom Pult nehmen, mit der Lade benutzen (eigenen Namen schreiben) und die Lade noch einmal mit Abstand öffnen. Freiwillig: die <b>Laden mit Namen</b> öffnen (die drei Schauspieler sind nicht tot; wer das weiß, kann den Blassen im Kulissenlager mit Namen ansprechen) und das Laken des Wäschers ansehen (−3 Stabilität, Bonuswürfel).'])
h2('Optional: die anderen vier')
p('Die vier Figuren, die man nicht spielt, gehen derselben Sache nach. Alle Begegnungen kosten keine Zeit, und man kann nichts falsch machen.')
steps(['<b>London:</b> Hale im Lesesaal des Museums, Albers in der Leichenhalle, Ashby in Highgate, Morrow im Verlag, Marchand im Sphinx Theatre. Erst fragen, was sie suchen, dann erzählen, was man selbst sucht: Rat, Notiz und Bonuswürfel (bei Albers 2 Stabilität).',
 '<b>Unterwegs:</b> Morrow steht an Deck der Hyades und später am Kai von Saint-Malo (wer Morrow spielt, trifft dort Marchand).',
 '<b>Paris:</b> Hale in der Bibliothèque nationale, Albers in Charenton, Ashby im Louvre, Marchand in der Rotonde, Morrow bei den Taxis an der Gare. Wer in London nicht erzählt hat, kann es hier nachholen (ein Bonuswürfel).',
 '<b>Villa:</b> Beim Empfang stehen alle vier rechts in der Eingangshalle. Wer mit allen spricht, bekommt eine Notiz.',
 '<b>Schlussakt:</b> Jeder, dem man erzählt hat, steht im Saal für einen auf: ein Bonuswürfel, ab drei Helfern zwei.'])
h2('Tiere')
p('Tiere kosten nichts und können nichts verderben. Luna liegt im Sphinx Theatre, Mira am Ofen im Wirtshaus von Saint-Cloud, der Hund Treiz im Gasthof von Kervys. Ansehen nennt den Namen, „Rede mit“ gibt eine Antwort, „Benutze“ streichelt. Das erste Streicheln jeder Katze gibt einen Punkt Stabilität zurück. Luna macht einen Buckel, wenn am Lichtpult Gelb brennt. Möwen und Krähen fliegen auf, wenn man nah kommt.')
h2('Optional: Die Erinnerung jeder Figur')
p('Jede Figur kann sich einmal daran erinnern, woher ihr eigener Gegenstand stammt: den Gegenstand im Inventar benutzen und „Mich erinnern, seit wann ich es habe“ wählen. Das geht fast überall, kostet keine Zeit und führt in eine kurze eigene Szene. Am Ende gibt es drei Punkte Stabilität zurück, eine Erkenntnis und einen Bonuswürfel. In der Szene bietet der Gegenstand beim Benutzen an, was dort mit ihm zu tun ist.')
steps(['<b>Hale, Antiquariat 1911:</b> am Lesepult alle drei Bände ansehen, dann den gelben aufschlagen.',
 '<b>Marchand, Garderobe 1921:</b> Solange ansprechen (das Lied), in den Spiegel sehen, Solange noch einmal ansprechen (sie gibt das Fläschchen), dann zur Bühne.',
 '<b>Morrow, Flandern 1917:</b> Motor ansehen, Messer benutzen und die Kontakte schaben, Ladefläche ansehen, Motor benutzen und fahren.',
 '<b>Albers, Charenton 1923:</b> mit dem Stethoskop alle drei Betten abhören, dann am Nachtpult eintragen.',
 '<b>Ashby, Atelier 1924:</b> alle drei Leinwände und den Farbentisch ansehen, die rechte Leinwand benutzen (zerschneiden oder wegdrehen), dann das Skizzenbuch benutzen und abzeichnen.'])
h2('Optional: Der Gepäckabschnitt Nr. 99 (London, Paris, Villa)')
steps(['<b>London, Embankment bei Nacht:</b> die Fahrkarte aus dem Hut auf der Brüstung nehmen. Auf ihrer Rückseite klebt ein Gepäckabschnitt vom Gare Montparnasse.',
 '<b>Paris, Gare Montparnasse:</b> auf dem Vorplatz die <b>Bahnhofshalle</b> benutzen, das führt in die Gepäckaufbewahrung. Dem Gepäckwart Brisset den Abschnitt zeigen.',
 'Die <b>Gepäckregale</b> ansehen und die <b>nasse graue Hutschachtel</b> unten rechts zweimal anklicken. Darin liegt das <b>Platzbuch</b>. Ertrag: Erkenntnis, Eintrag, ein Bonuswürfel.',
 '<b>Villa:</b> Das Platzbuch gilt bei Brun, Rivière und Orlow als Beweisstück, wenn man sie nach dem Diner warnt. Brun reagiert schon im Café La Rotonde darauf.'])
h1('Alle Enden')
p('<b>Eigene Enden:</b> Jede der fünf Figuren hat ein eigenes gutes Ende. Erreicht man einen der guten Ausgänge (Vorhang fällt, Hélène, Flucht, Nach London, Das andere Lied), endet die Geschichte mit dem Epilog dieser Figur: Hale „Die letzte Seite“, Marchand „Die letzte Vorstellung“, Morrow „Motor läuft“, Albers „Befund“, Ashby „Das letzte Bild“. Die Niederlagen (Asche und Ruinen, Der zweite Akt, Dunkelheit) sind für alle möglich.')
p('<b>Bonus-Ende – Carcosa:</b> Es gibt acht reguläre Enden (fünf eigene, drei Niederlagen). Wer alle fünf eigenen Enden gesehen hat, findet im Titelmenü den Punkt „✦ Der zweite Akt ✦“ und kann Carcosa von dort aus spielen.')
table([['Nr.','Titel','So erreicht man es'],
 ['1','Der Vorhang fällt','Licht aus, verstecken, Manuskript im Souffleurkasten <b>verbrennen</b>.'],
 ['2','Asche und Ruinen','Die Bombe nicht entschärfen; um 0:15 explodiert sie. Wer nicht im Theatertrakt ist, überlebt.'],
 ['3','Hélène','In der Loge Vautrin Ehering und Tagebuch zeigen.'],
 ['4','Der zweite Akt','Bombe entschärft und den Schlussakt bis 0:15 verstreichen lassen – oder in Carcosa das Wortduell mit dem König verlieren.'],
 ['5','Flucht nach Paris','Vor dem Finale durch den Schmugglertunnel fliehen (oder früher mit dem Wagen).'],
 ['6','Dunkelheit','Licht aus, aber vom Souffleur erwischt werden – das Manuskript verschwindet.'],
 ['7','Nach London','Im Souffleurkasten das Manuskript <b>mitnehmen</b> statt verbrennen.'],
 ['8','Das andere Lied','Cassilda mit dem Gegenlied aus dem Stück holen.'],
 ['✦','Der dritte Akt','Carcosa: Hélène erkennen, den König im Wortduell schlagen und mit dem Fährmann heimfahren.']],[12*mm,38*mm,115*mm])
n('Der Nachspann hängt davon ab, wie man flieht (Tunnel: Colette wartet am Pont de Sèvres, wenn sie dir vertraut und du die Bombe nicht entschärft hast; Wagen: Adler), ob Oberles Film verbrannt ist und was mit der Bombe geschah.')

import json as _j
_H=_j.load(open(os.path.join(ROOT,'tools/hinweise.json'),encoding='utf-8'))
h1('Anhang: Bonuswürfel')
p('<b>Verdienen:</b> Je drei Erkenntnisse bringen einen Bonuswürfel. Dazu kommt je einer für drei Hinweisketten. Mehr als fünf Würfel kann man nicht gleichzeitig besitzen; wer volle Taschen hat, sollte vorher einen einsetzen.')
p('<b>Einsetzen:</b> Vor einer Probe fragt das Spiel, ob ein Würfel eingesetzt werden soll. Dann wird die Zehnerstelle zweimal gewürfelt, und der bessere Wurf zählt: Aus 30 % werden etwa 51 %, aus 50 % etwa 75 %, aus 70 % etwa 91 %. Bei Abwehrwürfen (Stabilität, Mana, Willenskraft) geht es nicht. Im Finale gilt je Gegenlied höchstens ein Würfel. Das Ende ist auch ohne Würfel zu schaffen.')
p('Passen mehrere Hinweise zur Lage, blättert man mit den <b>Pfeilen</b> links und rechts (oder den Pfeiltasten). Vorn steht immer, was am jetzigen Ort zu tun ist, dahinter kommen der Hauptweg und freiwillige Nebensachen.')
p('<b>Laterne:</b> Wer in den Hinweis-Briefen die <b>Lösung</b> (dritter Brief) öffnet, bekommt für dieses Rätsel keine Erkenntnis. Wink und Hinweis sind frei.')
h2('Die drei Hinweisketten')
bullets(['<b>Hélène Vautrin</b> (alle fünf): ihr Tagebuch, ihr Brief, die Platte ohne Etikett im Arbeitszimmer, der Ehering im Teich, der Totenschein im Wandtresor.',
 '<b>Claire Aumont</b>, die Darstellerin der Cassilda (alle drei): in der Garderobe die Kostüme ansehen, im Arbeitszimmer das Bücherregal benutzen (Rechnungen), auf der Probebühne die zwei Stühle ansehen.',
 '<b>Der neunte Schauspieler</b> (vier von sechs): die Rechnungen im Arbeitszimmer (Buchführung), Anatole Bruns Zählung, Adlers oder Oberles Film, der fehlende Schatten, das Regiebuch auf der Probebühne, die neunte Rolle im Programmheft oder auf dem Theaterzettel.'])
h2('Alle 53 Erkenntnisse')
bullets(['<b>Überfahrt und Kervys:</b> Finch beruhigen · die hundertste Maske über Bord werfen · den Sender im Funkraum auf Welle 1925 finden · die fünfte Kiste im Heck öffnen · das Leuchtfeuer anzünden · Nanig die Wahrheit über Hélène sagen · Goulven nach dem Lied fragen oder ihn vorsichtig zurückholen · die Glocke in die Kapelle bringen · an Hélènes leerem Grab ein Licht anzünden.',
 '<b>London, freie Orte:</b> Gipsabgüsse in Soho · Spiegelbild in der Themse · Lichtpult im Sphinx Theatre · Lagerbuch in Wapping · Testament in Somerset House · Albert Quill in Bethlem.',
 '<b>Saint-Malo:</b> die drei Peilungen · die Kartei bis 1895.',
 '<b>Paris, freie Orte:</b> Eiffelturm · Notre-Dame · Katakomben · Louvre · Opéra · Père Lachaise · Platzbuch aus der Gepäckaufbewahrung · Dorf Saint-Cloud · das gelbe Kleid aus dem Teich · dem Teich das Kinderbild zeigen.',
 '<b>Zwischenspiele:</b> Hélènes Abend · Vautrins Rückblick · Vautrin auf das leere Boot ansprechen · die Erinnerung der eigenen Figur · den falschen Gast zur Rede stellen · im Schlussakt den eigenen Gegenstand einsetzen.',
 '<b>Paris:</b> Madame Boissard mit nur 10 Francs überzeugen · Anselme in Charenton mit Musik beruhigen · Brun in der Rotonde im Wortgefecht besiegen · mit Brun einen Cadavre exquis schreiben.',
 '<b>Kellerschlüssel</b> (je Durchgang meist nur eine davon): den Koch mit der Salonglocke weglocken · den Koch mit Champagner bestechen · den Schlüssel als Personal verkleidet bekommen.',
 '<b>Verstecke:</b> Hélènes Frisiertisch · unter dem Galerie-Parkett · hinter der Kaminrosette im Salon · in der Kaminuhr der Bibliothek · der Ring im Teich.',
 '<b>Hélène und Vautrin:</b> den verhängten Spiegel aufdecken · Hélènes Stimme auf der Platte hören · Vautrin mit dem Stück antworten (setzt die Seiten aus Oxford voraus).',
 '<b>Duclos:</b> die gelben Fingernägel bemerken.',
 '<b>Henri</b> (nur eine davon): auf die eigene Art der Figur überzeugen oder ihm Luciens Mitgliedsbuch zeigen.',
 '<b>Finale:</b> den Auftritt des Fremden im Saal mit dem Seidentuch vor den Augen überstehen · das Stück mit dem Gegenlied beenden.'])
h1('Anhang: Die Hinweis-Briefe')
p('Dieselben Hinweise, die im Spiel hinter der Laterne liegen – pro Situation drei Stufen: Wink, Hinweis, Lösung.')
for _h in _H:
    if _h['id']=='allg': continue
    table([['Wink','Hinweis','Lösung'],[_h['h'][0],_h['h'][1],_h['h'][2]]],[50*mm,55*mm,60*mm]) if False else None
    _n=['Wink','Hinweis','Lösung'] if len(_h['h'])>2 else ['Wink','Lösung']
    p('<b>'+str(_h.get('t') or _h['id'])+'</b> – '+' · '.join('<i>'+a+':</i> '+str(b) for a,b in zip(_n,_h['h']) if b))
out=os.path.join(ROOT,'adventure/Komplettloesung.pdf')
def deco(c,d):
    c.saveState(); c.setFont('Crimson',8.5); c.setFillColor(GOLD); c.drawString(18*mm,10*mm,'Der Gelbe Salon · Komplettlösung'); c.drawRightString(192*mm,10*mm,str(d.page)); c.restoreState()
SimpleDocTemplate(out,pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=18*mm,bottomMargin=18*mm,title='Der Gelbe Salon – Komplettlösung',author='Der Gelbe Salon').build(S,onFirstPage=deco,onLaterPages=deco)
print('ok',out)
