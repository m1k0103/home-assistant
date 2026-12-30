# home-assistant


### What is it?
A home assistant kind of device which uses a joilbroken Amazon Kindle 4 and an ESP8266, running MicroPython. The kindle (eventually) will automatically connect to the ESP and poll for an image. The ESP will host a web server where you can edit what is displayed on the kindle. This will be customisable so you'll be able to dynamically drag and drop and design what the kindle displays. When I have this working, I will design and 3D print a enclosure for both the kindle and esp, and decide if I want the whole thing running on a battery or rather on a cable.


---
Currently working on: avoiding the Kindle's DNS checks because they prevent connectivity to the ESP's access point.