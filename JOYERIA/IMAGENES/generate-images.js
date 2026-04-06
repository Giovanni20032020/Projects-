// Script para generar imágenes optimizadas con sharp
// Uso: node generate-images.js
// Requiere: npm i sharp

const sharp = require('sharp');
const fs = require('fs');

const images = [
  { src: 'PULSERA.jpg', name: 'PULSERA' },
  { src: 'ANILLO.png', name: 'ANILLO' },
  { src: 'COLLAR.jpg', name: 'COLLAR' },
  { src: 'LOGO.jpg', name: 'LOGO' }
];

const sizes = [400, 800];

async function make(img){
  if(!fs.existsSync(img.src)){
    console.warn(`${img.src} no existe, se omite.`);
    return;
  }
  for(const s of sizes){
    const jpgOut = `${img.name}-${s}.jpg`;
    const webpOut = `${img.name}-${s}.webp`;
    await sharp(img.src)
      .resize(s)
      .jpeg({quality:85})
      .toFile(jpgOut);
    await sharp(img.src)
      .resize(s)
      .webp({quality:80})
      .toFile(webpOut);
    console.log(`Generado ${jpgOut} y ${webpOut}`);
  }
}

(async ()=>{
  for(const i of images) await make(i);
  console.log('Generación completa');
})();