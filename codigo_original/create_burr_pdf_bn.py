from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth

OUT='/tmp/Guia_puzle_bn_borrador.pdf'
PHOTO='/tmp/puzle_faces/Conjunto de piezas/IMG_9187.jpg'
W,H=A4
c=canvas.Canvas(OUT,pagesize=A4)
c.setTitle('Guía ilustrada para montar tu puzle de seis piezas')
c.setAuthor('Guía de montaje')
NAVY=colors.black; GREY=colors.HexColor('#444444')
PIECES=[('A','Azul','#000000',.17,.23),('B','Naranja','#000000',.38,.23),('C','Verde','#000000',.59,.23),('D','Rojo','#000000',.15,.62),('E','Morado','#000000',.38,.62),('F','Turquesa','#000000',.59,.62)]

def para(txt,x,y,width=515,size=10,leading=14,bold=False):
    font='Helvetica-Bold' if bold else 'Helvetica'
    c.setFont(font,size)
    words=txt.split();line='';lines=[]
    for w in words:
        candidate=(line+' '+w).strip()
        if stringWidth(candidate,font,size)>width and line:
            lines.append(line);line=w
        else:line=candidate
    if line:lines.append(line)
    for line in lines:
        c.drawString(x,y,line);y-=leading
    return y

def header(title,page):
    c.setFillColor(NAVY);c.setFont('Helvetica-Bold',19);c.drawString(40,H-52,title)
    c.setStrokeColor(colors.HexColor('#000000'));c.line(40,H-66,W-40,H-66)
    c.setFillColor(GREY);c.setFont('Helvetica',8);c.drawRightString(W-40,25,str(page))

def step(n,title,desc,y):
    c.setFillColor(NAVY);c.setFont('Helvetica-Bold',13);c.drawString(40,y,f'{n}. {title}');y-=19
    c.setFillColor(colors.HexColor('#000000'));y=para(desc,40,y,515,10,14)
    y-=5
    c.drawImage(ImageReader(f'/tmp/burr_bn_step_{n}.png'),40,y-192,width=515,height=202,preserveAspectRatio=True,anchor='c',mask='auto')
    return y-210

header('Guía para imprimir en blanco y negro',1)
c.setFillColor(colors.HexColor('#000000'))
y=para('Esta es tu foto del ZIP. Las letras corresponden a las carpetas de tus piezas. En cada dibujo, la pieza rayada es la que debes colocar.',40,H-90,515,10.5,15)
c.setFillColor(colors.HexColor('#000000'));c.setFont('Helvetica-Bold',9.5)
c.drawString(40,H-122,'VERSIÓN CORREGIDA · PREPARADA PARA IMPRESORA EN BLANCO Y NEGRO')
photo_x=40;photo_y=310;photo_w=515;photo_h=386.25
c.drawImage(ImageReader(PHOTO),photo_x,photo_y,width=photo_w,height=photo_h)
for letter,label,color,px,py in PIECES:
    x=photo_x+px*photo_w;y=photo_y+(1-py)*photo_h
    c.setFillColor(colors.HexColor(color));c.setStrokeColor(colors.white);c.setLineWidth(1)
    c.circle(x,y,10,fill=1,stroke=1)
    c.setFillColor(colors.white);c.setFont('Helvetica-Bold',11);c.drawCentredString(x,y-4,letter)
c.setFillColor(colors.black);c.setFont('Helvetica-Bold',10)
c.drawString(40,283,'RAYAS = pieza que se coloca en ese paso.')
c.setFillColor(NAVY);c.setFont('Helvetica-Bold',12);c.drawString(40,255,'Orden de colocación: B → D → A → C → F → E')
c.setFillColor(colors.HexColor('#000000'))
y=para('Mantén el conjunto orientado como en los dibujos. Sujeta las piezas con la mano para que no se separen.',40,231,515,10,14)
y=para('Los dibujos se han contrastado con las caras fotografiadas. El montaje se ha comprobado en un modelo por ordenador, pero no con las piezas físicas: si algo no entra, no lo fuerces.',40,y-8,515,9.5,14)
c.showPage()

pages=[
 [('B: la primera pieza','Pon B de pie como en el dibujo: el bloque más grueso abajo, el saliente superior a la derecha y el hueco hacia ti.'),('D: la pieza con forma de E','Gira D para que sus dos ranuras miren hacia abajo. Acércala desde la derecha del dibujo y deslízala hacia B hasta alcanzar la posición de la derecha.')],
 [('A: la pieza A','Pon A horizontal y perpendicular a D. Acércala desde abajo y súbela hasta que sus muescas encajen en la unión.'),('C: la pieza C','Sujeta el conjunto. Acerca C desde abajo y súbela; queda paralela y justo debajo de D, como en la imagen de la derecha.')],
 [('F: la pieza F','Pon F en vertical, a la derecha del dibujo. Deslízala lateralmente hacia el conjunto hasta que quede paralela a B.'),('E: la barra lisa','Introduce E por el canal libre, desde la izquierda del dibujo hacia la derecha, hasta centrarla. Las seis piezas forman una cruz y quedan sujetas.')]
]
for idx,pair in enumerate(pages):
    header('Montaje paso a paso',idx+2)
    y=H-93
    for k,(title,desc) in enumerate(pair):
        n=idx*2+k+1
        y=step(n,title,desc,y)
        if k==0:
            c.setStrokeColor(colors.HexColor('#000000'));c.line(40,y-3,W-40,y-3);y-=23
    c.showPage()
c.save()
print(OUT)
