# VoiceTodoMail - Windows Desktop Versie

Een Windows desktop applicatie waarmee je gedachten/to-do's kunt inspreken die automatisch naar je e-mail worden verzonden.

## Functionaliteiten

- **Spraakherkenning**: Spreek je gedachten in via de knop
- **Nederlandse taal**: Spraakherkenning is ingesteld op Nederlands
- **E-mail verzending**: Herkende tekst wordt naar je standaard e-mail client gestuurd
- **E-mail opslaan**: Je e-mailadres wordt onthouden voor volgende keer
- **Auto-verzenden**: Optioneel automatisch verzenden na inspreken

## Installatie

### Optie 1: Gebruik de EXE (aanbevolen)

1. Download `VoiceTodoMail.exe` uit de `dist` map
2. Dubbelklik om te starten
3. Geen verdere installatie nodig!

### Optie 2: Bouw zelf de EXE

#### Vereisten

- Windows 10 of nieuwer
- Python 3.8 of nieuwer ([Download hier](https://www.python.org/downloads/))
- Werkende microfoon
- Internetverbinding (voor Google spraakherkenning)

#### Stappen

1. Open Command Prompt in deze map
2. Voer uit: `build.bat`
3. De EXE wordt gemaakt in `dist\VoiceTodoMail.exe`

Of handmatig:

```batch
pip install -r requirements.txt
pyinstaller --onefile --windowed --name VoiceTodoMail voicetodomail.py
```

### Optie 3: Direct uitvoeren (zonder EXE)

```batch
pip install -r requirements.txt
python voicetodomail.py
```

## Hoe te gebruiken

1. Start VoiceTodoMail.exe
2. Vul je e-mailadres in (wordt onthouden)
3. Optioneel: vink "Automatisch verzenden" aan
4. Klik op de blauwe knop "Klik om te spreken"
5. Spreek je gedachte/to-do in
6. De tekst wordt herkend en getoond
7. Klik op "Verzenden naar e-mail"
8. Je standaard e-mail programma opent met het bericht

## Probleemoplossing

### "Geen microfoon gevonden"
- Controleer of je microfoon is aangesloten
- Controleer Windows geluidsinstellingen
- Geef de app toegang tot de microfoon in Windows Privacy instellingen

### "Spraak niet herkend"
- Spreek duidelijker
- Zorg voor een rustige omgeving
- Controleer je internetverbinding

### "PyAudio installatie mislukt"
Op Windows moet je mogelijk de Visual C++ Build Tools installeren:
1. Download van [Microsoft](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. Installeer de "Desktop development with C++" workload
3. Probeer opnieuw: `pip install pyaudio`

## Technische details

- **Taal**: Python 3
- **GUI**: Tkinter
- **Spraakherkenning**: SpeechRecognition + Google Speech API
- **E-mail**: Standaard e-mail client via mailto protocol
