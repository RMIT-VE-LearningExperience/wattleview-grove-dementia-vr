from PIL import Image
W='/path/to/CharacterDesign/Captures/persons/R1_Maria82_R1_front_face.png'
im=Image.open(W).convert('RGB'); print(im.size); im.resize((im.width//2,im.height//2)).save('/tmp/star11/r1face.jpg',quality=92)
