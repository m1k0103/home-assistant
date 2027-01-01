# home-assistant


### What is it?
A home assistant kind of device which uses a joilbroken Amazon Kindle 4 and an ESP8266, running MicroPython. The kindle (eventually) will automatically connect to the ESP and poll for an image. The ESP will host a web server where you can edit what is displayed on the kindle. This will be customisable so you'll be able to dynamically drag and drop and design what the kindle displays. When I have this working, I will design and 3D print a enclosure for both the kindle and esp, and decide if I want the whole thing running on a battery or rather on a cable.


---
Last finished: First working prototype. Uploaded images are processed, scaled, reduced in size, and turned into grayscale client side so the ESP doesnt have to do the processing, then saved so the Kindle can poll for it.

---

TODO:
- Work on being able to create a template of what the kindle should display on the client side
- Be able to upload a template, so that it can just be polled by Kindle.

---
### AI Usage within the Project.
AI code was only used where declared in the comments. Apart from that, AI was used when debugging or researching solutions for problems, and it was told not to provide any code samples.
