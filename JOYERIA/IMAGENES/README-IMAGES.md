Generar imágenes optimizadas para la web

Este archivo explica cómo generar versiones optimizadas (WebP / JPG) de las imágenes de `IMAGENES/` usando ImageMagick (PowerShell) o Node.js con `sharp`.

Archivos objetivo por producto (ejemplo para PULSERA):
- PULSERA-400.jpg  -> versión JPEG 400px de ancho
- PULSERA-800.jpg  -> versión JPEG 800px de ancho
- PULSERA-400.webp -> versión WebP 400px
- PULSERA-800.webp -> versión WebP 800px

Requisitos
- Opción A (Windows PowerShell + ImageMagick): instala ImageMagick o `magick` en PATH.
- Opción B (Node.js): instala `sharp` (npm i sharp)

PowerShell (ImageMagick) - comandos
# Desde la carpeta IMAGENES
magick PULSERA.jpg -resize 400x -quality 80 PULSERA-400.jpg
magick PULSERA.jpg -resize 800x -quality 85 PULSERA-800.jpg
magick PULSERA.jpg -resize 400x -quality 80 PULSERA-400.webp
magick PULSERA.jpg -resize 800x -quality 85 PULSERA-800.webp

magick ANILLO.png -resize 400x -quality 80 ANILLO-400.jpg
magick ANILLO.png -resize 800x -quality 85 ANILLO-800.jpg
magick ANILLO.png -resize 400x -quality 80 ANILLO-400.webp
magick ANILLO.png -resize 800x -quality 85 ANILLO-800.webp

magick COLLAR.jpg -resize 400x -quality 80 COLLAR-400.jpg
magick COLLAR.jpg -resize 800x -quality 85 COLLAR-800.jpg
magick COLLAR.jpg -resize 400x -quality 80 COLLAR-400.webp
magick COLLAR.jpg -resize 800x -quality 85 COLLAR-800.webp

Opcional: generar logo optimizado
magick LOGO.jpg -resize 200x LOGO-small.jpg
magick LOGO.jpg -resize 400x LOGO-400.webp

Node.js (sharp) - script rápido
const sharp = require('sharp');
const sizes = [400, 800];
async function make(name){
  for(const s of sizes){
    await sharp(name)
      .resize(s)
      .jpeg({quality:85})
      .toFile(name.replace(/\.(jpg|png)$/i, `-${s}.jpg`));
    await sharp(name)
      .resize(s)
      .webp({quality:80})
      .toFile(name.replace(/\.(jpg|png)$/i, `-${s}.webp`));
  }
}

make('PULSERA.jpg');
make('ANILLO.png');
make('COLLAR.jpg');

Notas
- Ajusta `quality` si quieres archivos más pequeños.
- Si necesitas, puedo generar los comandos exactos para tu sistema o crear los archivos optimizados aquí si das permiso para sobrescribir.
