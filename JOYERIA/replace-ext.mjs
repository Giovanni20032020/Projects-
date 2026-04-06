import fs from 'fs';

['index.html', 'main.js'].forEach(file => {
  let content = fs.readFileSync(file, 'utf8');
  // Reemplazar todas las extensiones por .webp para las variables conocidas
  content = content.replace(/\/(HERO|PULSERA|ANILLO|COLLAR_LUJO|ARETES|COLLAR|ARTISAN)\.(png|jpg|jpeg)/gi, '/$1.webp');
  fs.writeFileSync(file, content);
  console.log(`Updated ${file}`);
});
