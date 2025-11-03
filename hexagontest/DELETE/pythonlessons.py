from dataclasses import dataclass
from datetime import datetime

class Dog:
  def __init__(self, name, breed):
    print(f"New Dog Class of name {name}")
    self.name=name
    self.breed=breed


mydog1=Dog("Bobby","chusco")
mydog2=Dog("Karlo", "fino")

print(mydog1.name, "es ", mydog1.breed)
print(mydog2.name, "es ", mydog2.breed)



@dataclass
class MeterReading:
    """Data transfer object for meter readings"""
    meter_id: str
    i1: float
    i2: float
    i3: float
    timestamp: datetime

meter01 = MeterReading("m01", 15.11, 14.9, 15.45, datetime(2025,10,28))
print("data type:", type(meter01.timestamp))
print(meter01.i1+meter01.i2)
print(meter01.timestamp)
