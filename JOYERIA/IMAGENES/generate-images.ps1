# Generar versiones optimizadas de las imágenes en la carpeta IMAGENES
# Requiere ImageMagick (magick) en PATH

$images = @(
    @{src='PULSERA.jpg'; name='PULSERA'},
    @{src='ANILLO.png'; name='ANILLO'},
    @{src='COLLAR.jpg'; name='COLLAR'},
    @{src='LOGO.jpg'; name='LOGO'}
)

$sizes = @(400,800)

foreach($img in $images){
    foreach($s in $sizes){
        $in = $img.src
        $base = $img.name
        $jpgOut = "${base}-$s.jpg"
        $webpOut = "${base}-$s.webp"
        if(Test-Path $in){
            Write-Host "Generando $jpgOut y $webpOut desde $in..."
            magick "$in" -resize ${s}x -quality 80 "$jpgOut"
            magick "$in" -resize ${s}x -quality 80 "$webpOut"
        } else {
            Write-Warning "No se encontró $in, se omite."
        }
    }
}

Write-Host "Generación completada. Comprueba los archivos en la carpeta IMAGENES."