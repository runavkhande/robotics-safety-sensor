// Reference Arduino Uno relay receiver based on the report's code excerpt.
// A '1' command drives the output HIGH; a '0' command drives it LOW.
// Confirm the actual relay module polarity and wiring before connecting equipment.

const byte RELAY_PIN = 12;
const unsigned long COMMAND_TIMEOUT_MS = 1000;

unsigned long lastCommandMillis = 0;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, HIGH); // Default to the report's stop command.
  Serial.begin(9600);
  lastCommandMillis = millis();
}

void loop() {
  while (Serial.available() > 0) {
    const char command = static_cast<char>(Serial.read());
    if (command == '1') {
      digitalWrite(RELAY_PIN, HIGH);
      lastCommandMillis = millis();
    } else if (command == '0') {
      digitalWrite(RELAY_PIN, LOW);
      lastCommandMillis = millis();
    }
  }

  // If the computer stops sending camera-status messages, request a stop.
  if (millis() - lastCommandMillis > COMMAND_TIMEOUT_MS) {
    digitalWrite(RELAY_PIN, HIGH);
  }
}
