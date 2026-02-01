# VoiceTodoMail

Een Android app waarmee je gedachten/to-do's kunt inspreken die automatisch naar je e-mail worden verzonden.

## Functionaliteiten

- **Spraakherkenning**: Spreek je gedachten in via de grote ronde knop
- **Nederlandse taal**: Spraakherkenning is ingesteld op Nederlands
- **E-mail verzending**: Herkende tekst wordt direct naar je e-mail gestuurd
- **E-mail opslaan**: Je e-mailadres wordt onthouden voor volgende keer
- **Auto-verzenden**: Optioneel automatisch verzenden na inspreken

## Hoe te gebruiken

1. Open de app
2. Vul je e-mailadres in (wordt onthouden)
3. Optioneel: vink "Automatisch verzenden" aan
4. Druk op de grote blauwe knop
5. Spreek je gedachte/to-do in
6. De tekst wordt herkend en getoond
7. Druk op "Verzenden naar e-mail" (of automatisch bij auto-verzend)
8. Kies je e-mail app om te verzenden

## Bouwen en installeren

### Vereisten

- Android Studio (Arctic Fox of nieuwer)
- Android SDK 34
- Kotlin 1.9+

### Stappen

1. Open Android Studio
2. Kies "Open an existing project"
3. Selecteer de `VoiceTodoMail` map
4. Wacht tot Gradle sync klaar is
5. Sluit je Android telefoon aan (USB debugging aan) of start een emulator
6. Klik op "Run" (groene play knop)

### APK bouwen

```bash
cd VoiceTodoMail
./gradlew assembleDebug
```

De APK vind je in: `app/build/outputs/apk/debug/app-debug.apk`

### Release APK bouwen

```bash
./gradlew assembleRelease
```

## Permissies

De app vraagt om de volgende permissies:

- **Microfoon**: Voor spraakherkenning
- **Internet**: Voor Google's spraakherkenning service

## Technische details

- **Min SDK**: 24 (Android 7.0)
- **Target SDK**: 34 (Android 14)
- **Taal**: Kotlin
- **UI**: XML layouts met ViewBinding
- **Spraakherkenning**: Android SpeechRecognizer API

## Tips

- Zorg voor een goede internetverbinding voor spraakherkenning
- Spreek duidelijk en niet te snel
- De app werkt het beste in een rustige omgeving
