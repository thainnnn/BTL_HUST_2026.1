#include <Servo.h>
#include <string.h>

const int trigPin = 3;
const int echoPin = 2;
const int waterLevel = 30;
const int motorPin = 10;
unsigned long lastMillis = 0;
unsigned long currentMillis =0;
const int ldrDoPin = A0;
String inf;

Servo Servo1;
int servoPos = 0;
bool isOpen = 0;
int timeSet = 5000;
int distanceSet = 30;
bool isPumpOn = false;

void closeLoof(){
  // Control Servo
  Serial.println("AUTOCLOSE");
  for(int i = servoPos; i >= 0; i-=5){
  	Servo1.write(i);
    delay(100);
  }
  servoPos = 0;
}
void openLoof(){
    // Control Servo
  Serial.println("AUTOOPEN");
  for(int i = servoPos; i <= 180; i+=5){
  	Servo1.write(i);
    delay(100);
  }
  servoPos = 180;
}

void adjustLoop(int p){
  if(servoPos <= p){
    for(int i = servoPos; i <= p; i+=5){
        Servo1.write(i);
        delay(100);
    }
  } else {
    for(int i = servoPos; i >= p; i-=5){
      Servo1.write(i);
      delay(100);
    }
  }
  servoPos = p;
}

void PUMP(unsigned long currentMillis1){
  if (currentMillis1 - lastMillis >= timeSet){
  	lastMillis = currentMillis1;
    if (getDistance() >= distanceSet & isPumpOn == false){
      isPumpOn = true;
      digitalWrite(motorPin, HIGH);
    } else {
      isPumpOn = false;
      digitalWrite(motorPin, LOW);
    }
  }
}

void PUMP_ON(){
  if (isPumpOn == false){
    isPumpOn = true;
    digitalWrite(motorPin, HIGH);
  }
}
void PUMP_OFF(){
  if (isPumpOn == true){
    isPumpOn = false;
    digitalWrite(motorPin, LOW);
  }
}
/*
float getDistance(){
  float distance = 0;
  // ULTRASONIC SENSOR
  
  for(int i = 0; i < 10; i++){
    digitalWrite(trigPin, LOW);
    delayMicroseconds(2);
    digitalWrite(trigPin, HIGH);
    delayMicroseconds(10);
    digitalWrite(trigPin, LOW);
    float duration = pulseIn(echoPin, HIGH, 30000UL);
    distance += duration * 0.0342 / 2;
  }
  return distance / 10;
}
*/

float getDistance(){
  float distance = 0;
  // ULTRASONIC SENSOR
  
  
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  float duration = pulseIn(echoPin, HIGH, 30000UL);
  distance += duration * 0.0342 / 2;
  
  return distance;
}

void setup(){

  pinMode(ldrDoPin, INPUT);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(motorPin, OUTPUT);
  
  Servo1.attach(5);
  Servo1.write(0);
  
  Serial.begin(9600);
  digitalWrite(motorPin, LOW);
}

bool isAuto = true;
bool wantToPump = false;
void loop(){
  inf = Serial.readStringUntil('\n');
  inf.trim();
  if(inf.length() > 0){
    if(inf == "AUTO"){
      isAuto = true;
    } else if(inf == "MANUAL"){
      isAuto = false;
    } else if(inf == "OPEN"){
      wantToPump = true;
    } else if(inf == "CLOSE"){
      wantToPump = false;
    } else if(inf == "c"){
    	Serial.println(getDistance());
    } else {
      int p = inf.toInt();
      if(!isAuto){
      	adjustLoop(p);
      	Serial.println(p);
      }
    }
    Serial.print("CMD: ");
    Serial.println(inf);
  }

  if(isAuto){
    // LDR SENSOR
    int ldrStatus = analogRead(ldrDoPin);
    if(ldrStatus < 400 and isOpen == 1){
      closeLoof();
      isOpen = 0;
    } else if (ldrStatus > 400 and isOpen == 0){
      openLoof();
      isOpen = 1;
    }
    currentMillis = millis();
    PUMP(currentMillis);
    // digitalWrite(motorPin, HIGH);
  }
  if(!isAuto && wantToPump) PUMP_ON();
  if(!isAuto && !wantToPump) PUMP_OFF();

  
  
  return;
 
  
}