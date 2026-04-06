import fs from 'fs';
import path from 'path';
import sharp from 'sharp';

const dir = './public';
fs.readdirSync(dir).forEach(file => {
    if (file.match(/\.(png|jpg|jpeg)$/i)) {
        const inputPath = path.join(dir, file);
        const outputPath = path.join(dir, file.replace(/\.(png|jpg|jpeg)$/i, '.webp'));
        sharp(inputPath)
            .webp({ quality: 80 })
            .toFile(outputPath)
            .then(() => console.log(`Converted ${file} to .webp`))
            .catch(err => console.error(err));
    }
});
