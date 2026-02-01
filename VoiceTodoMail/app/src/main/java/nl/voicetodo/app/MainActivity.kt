package nl.voicetodo.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import nl.voicetodo.app.databinding.ActivityMainBinding
import java.text.SimpleDateFormat
import java.util.*

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var speechRecognizer: SpeechRecognizer
    private var isListening = false

    companion object {
        private const val RECORD_AUDIO_PERMISSION_CODE = 1
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setupSpeechRecognizer()
        setupClickListeners()
        loadSavedEmail()
    }

    private fun loadSavedEmail() {
        val prefs = getSharedPreferences("VoiceTodoPrefs", MODE_PRIVATE)
        val savedEmail = prefs.getString("email", "")
        binding.emailInput.setText(savedEmail)
    }

    private fun saveEmail(email: String) {
        val prefs = getSharedPreferences("VoiceTodoPrefs", MODE_PRIVATE)
        prefs.edit().putString("email", email).apply()
    }

    private fun setupSpeechRecognizer() {
        if (!SpeechRecognizer.isRecognitionAvailable(this)) {
            Toast.makeText(this, "Spraakherkenning niet beschikbaar op dit apparaat", Toast.LENGTH_LONG).show()
            return
        }

        speechRecognizer = SpeechRecognizer.createSpeechRecognizer(this)
        speechRecognizer.setRecognitionListener(object : RecognitionListener {
            override fun onReadyForSpeech(params: Bundle?) {
                runOnUiThread {
                    binding.statusText.text = "Luisteren..."
                    binding.recordButton.setBackgroundResource(R.drawable.button_recording)
                }
            }

            override fun onBeginningOfSpeech() {
                runOnUiThread {
                    binding.statusText.text = "Spreek nu..."
                }
            }

            override fun onRmsChanged(rmsdB: Float) {}

            override fun onBufferReceived(buffer: ByteArray?) {}

            override fun onEndOfSpeech() {
                runOnUiThread {
                    binding.statusText.text = "Verwerken..."
                    isListening = false
                    binding.recordButton.setBackgroundResource(R.drawable.button_normal)
                }
            }

            override fun onError(error: Int) {
                runOnUiThread {
                    isListening = false
                    binding.recordButton.setBackgroundResource(R.drawable.button_normal)
                    val errorMessage = when (error) {
                        SpeechRecognizer.ERROR_NO_MATCH -> "Geen spraak herkend, probeer opnieuw"
                        SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> "Geen spraak gedetecteerd"
                        SpeechRecognizer.ERROR_AUDIO -> "Audio opname fout"
                        SpeechRecognizer.ERROR_CLIENT -> "Client fout"
                        SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "Geen microfoon permissie"
                        SpeechRecognizer.ERROR_NETWORK -> "Netwerk fout"
                        SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "Netwerk timeout"
                        SpeechRecognizer.ERROR_SERVER -> "Server fout"
                        else -> "Fout opgetreden ($error)"
                    }
                    binding.statusText.text = errorMessage
                }
            }

            override fun onResults(results: Bundle?) {
                runOnUiThread {
                    val matches = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                    if (!matches.isNullOrEmpty()) {
                        val spokenText = matches[0]
                        binding.recognizedText.text = spokenText
                        binding.statusText.text = "Tekst herkend!"
                        binding.sendButton.visibility = View.VISIBLE

                        // Automatisch verzenden als optie is ingeschakeld
                        if (binding.autoSendCheckbox.isChecked) {
                            sendEmail(spokenText)
                        }
                    } else {
                        binding.statusText.text = "Geen tekst herkend"
                    }
                }
            }

            override fun onPartialResults(partialResults: Bundle?) {
                val matches = partialResults?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                if (!matches.isNullOrEmpty()) {
                    runOnUiThread {
                        binding.recognizedText.text = matches[0]
                    }
                }
            }

            override fun onEvent(eventType: Int, params: Bundle?) {}
        })
    }

    private fun setupClickListeners() {
        binding.recordButton.setOnClickListener {
            if (isListening) {
                stopListening()
            } else {
                checkPermissionAndStartListening()
            }
        }

        binding.sendButton.setOnClickListener {
            val text = binding.recognizedText.text.toString()
            if (text.isNotEmpty() && text != "Je ingesproken tekst verschijnt hier...") {
                sendEmail(text)
            } else {
                Toast.makeText(this, "Spreek eerst een bericht in", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun checkPermissionAndStartListening() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO)
            != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(
                this,
                arrayOf(Manifest.permission.RECORD_AUDIO),
                RECORD_AUDIO_PERMISSION_CODE
            )
        } else {
            startListening()
        }
    }

    private fun startListening() {
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, "nl-NL")
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
        }

        isListening = true
        binding.sendButton.visibility = View.GONE
        speechRecognizer.startListening(intent)
    }

    private fun stopListening() {
        isListening = false
        speechRecognizer.stopListening()
        binding.recordButton.setBackgroundResource(R.drawable.button_normal)
        binding.statusText.text = "Druk op de knop om te beginnen"
    }

    private fun sendEmail(text: String) {
        val email = binding.emailInput.text.toString().trim()

        if (email.isEmpty()) {
            Toast.makeText(this, "Vul eerst je e-mailadres in", Toast.LENGTH_SHORT).show()
            binding.emailInput.requestFocus()
            return
        }

        // E-mail opslaan voor volgende keer
        saveEmail(email)

        val dateFormat = SimpleDateFormat("dd-MM-yyyy HH:mm", Locale.getDefault())
        val currentDate = dateFormat.format(Date())

        val subject = "To-Do: $currentDate"
        val body = """
            |Nieuwe to-do item ingesproken op $currentDate:
            |
            |$text
            |
            |---
            |Verzonden via VoiceTodoMail
        """.trimMargin()

        val emailIntent = Intent(Intent.ACTION_SEND).apply {
            type = "message/rfc822"
            putExtra(Intent.EXTRA_EMAIL, arrayOf(email))
            putExtra(Intent.EXTRA_SUBJECT, subject)
            putExtra(Intent.EXTRA_TEXT, body)
        }

        try {
            startActivity(Intent.createChooser(emailIntent, "Kies e-mail app"))
            binding.statusText.text = "E-mail wordt verzonden..."

            // Reset na verzenden
            binding.recognizedText.text = "Je ingesproken tekst verschijnt hier..."
            binding.sendButton.visibility = View.GONE
        } catch (e: Exception) {
            Toast.makeText(this, "Geen e-mail app gevonden", Toast.LENGTH_LONG).show()
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == RECORD_AUDIO_PERMISSION_CODE) {
            if (grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                startListening()
            } else {
                Toast.makeText(this, "Microfoon permissie is nodig voor spraakherkenning", Toast.LENGTH_LONG).show()
            }
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        if (::speechRecognizer.isInitialized) {
            speechRecognizer.destroy()
        }
    }
}
