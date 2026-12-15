/*
  led_indicator.ino - Gomi Bunseki LED check  v2
  'C' = combustible      -> RED    (pin 9)
  'U' = non-combustible  -> GREEN  (pin 8)
  'R' = recyclable       -> YELLOW (pin 11)  <- NEW: add 1 LED + 220 ohm resistor
  'B' = more than one    -> RED + GREEN + YELLOW (mixed: remove items)
  'N' = nothing          -> BLUE   (pin 10)
*/
const int LED_NONCOMB = 8;   // green
const int LED_COMB    = 9;   // red
const int LED_NONE    = 10;  // blue
const int LED_RECYCLE = 11;  // yellow (new)

unsigned long lastMsg = 0;
const unsigned long TIMEOUT_MS = 1000;

void setLeds(bool u, bool c, bool r, bool n) {
  digitalWrite(LED_NONCOMB, u ? HIGH : LOW);
  digitalWrite(LED_COMB,    c ? HIGH : LOW);
  digitalWrite(LED_RECYCLE, r ? HIGH : LOW);
  digitalWrite(LED_NONE,    n ? HIGH : LOW);
}

void setup() {
  pinMode(LED_NONCOMB, OUTPUT);
  pinMode(LED_COMB, OUTPUT);
  pinMode(LED_RECYCLE, OUTPUT);
  pinMode(LED_NONE, OUTPUT);
  Serial.begin(9600);
  for (int i = 0; i < 2; i++) {          // self-test: all LEDs blink twice
    setLeds(true, true, true, true);    delay(300);
    setLeds(false, false, false, false); delay(300);
  }
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    lastMsg = millis();
    switch (cmd) {
      case 'C': setLeds(false, true,  false, false); break;
      case 'U': setLeds(true,  false, false, false); break;
      case 'R': setLeds(false, false, true,  false); break;
      case 'B': setLeds(true,  true,  true,  false); break;
      case 'N': setLeds(false, false, false, true ); break;
      default: break;
    }
  }
  if (millis() - lastMsg > TIMEOUT_MS) {  // safety: no message for 1 s -> all off
    setLeds(false, false, false, false);
  }
}
