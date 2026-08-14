# ig-nofollowback

Script chiquito en Python para ver quién sigues en Instagram que no te sigue de vuelta. Sin librerías externas, sin base de datos, sin nada guardado: le pasás tu cookie de sesión y te tira un `.txt` con la lista.

No es scraping raro ni un bot: usa tu propia sesión, básicamente hace lo mismo que hace tu navegador cuando entrás a Instagram, solo que de forma automática y paginando por vos.

## Requisitos

- Python 3.8 o más nuevo
- Nada más. En serio: no hay librerías que instalar, no hay `pip install` de nada. Todo lo que usa (`urllib`, `http.cookiejar`, etc.) ya viene incluido con Python de fábrica.

## Cómo conseguir la cookie

1. Instalá la extensión **Cookie-Editor** en tu navegador (Chrome, Firefox, Edge, lo que uses).
2. Entrá a instagram.com ya logueado con tu cuenta.
3. Abrí Cookie-Editor, tocá **Export** y elegí **Header String**. Eso te copia un texto largo tipo `sessionid=...; csrftoken=...; ig_did=...; mid=...; ...`
4. Guardá ese texto para el paso siguiente (no lo compartas con nadie, es literalmente tu sesión iniciada).

## Uso

```bash
python3 ig.py
```

El script te va a pedir que pegues la cookie. La pegás completa en una línea, enter, y listo — se pone a bajar seguidores y seguidos (paginado de a 200, con una pausa corta entre página y página para no mandar todo de golpe).

Cuando termina te deja `nofollowback.txt` en la misma carpeta, con un usuario por línea.

## Usarlo desde el celular

El script es Python puro, así que corre en cualquier lado que tenga un intérprete de Python y conexión a internet — incluido el celular.

### Android (Termux)

Termux te da una terminal Linux completa, así que esto anda sin vueltas.

1. Instalá [Termux](https://termux.dev) — mejor bajarlo de F-Droid, la versión de Play Store quedó vieja y ya no la actualizan.
2. Abrí Termux y pegá esto (actualiza paquetes e instala Python y git de una):
   ```bash
   pkg update && pkg upgrade && pkg install python git
   ```
3. Cloná el repo:
   ```bash
   git clone https://github.com/aoi1488/ig-nofollowback
   cd ig-nofollowback
   ```
4. Correlo normal:
   ```bash
   python ig.py
   ```

Para sacar el Header String necesitás la extensión Cookie-Editor en un navegador — en Android podés usar Kiwi Browser, que soporta extensiones de Chrome como si fuera de escritorio. Una vez que la tenés copiada, la pegás en Termux tal cual.

### iPhone (iSH)

iSH emula un Linux (Alpine) arriba de iOS. Funciona, pero es notablemente más lento porque está emulando un CPU x86 sobre el chip de Apple — para algo tan simple como este script no debería ser un problema, solo tené paciencia si tenés muchos seguidores.

1. Instalá [iSH](https://ish.app) desde el App Store.
2. Abrila y pegá esto (actualiza Alpine e instala Python y git de una):
   ```sh
   apk update && apk add python3 git
   ```
3. Cloná el repo:
   ```sh
   git clone https://github.com/aoi1488/ig-nofollowback
   cd ig-nofollowback
   ```
4. Correlo (en Alpine el comando es `python3`, no `python`):
   ```sh
   python3 ig.py
   ```

Igual que con Termux, la cookie la tenés que sacar desde otro lado — iSH es solo terminal, no tiene navegador integrado.

## Leer el resultado

El script ya te imprime la lista en pantalla al terminar, pero además queda guardada en `nofollowback.txt` por si la querés revisar después, pasarla a otro lado, o abrirla con algo más cómodo que la terminal.

**En Termux:** es un archivo de texto plano, un usuario por línea. Lo más rápido:
```bash
cat nofollowback.txt
```
Si tenés muchos nombres y querés ir viendo de a poco en vez de que se te vaya todo de largo:
```bash
less nofollowback.txt
```
(`q` para salir). Si preferís verlo con una app normal del teléfono, corré `termux-setup-storage` una vez para darle permiso a Termux de acceder al almacenamiento, copiá el archivo a la carpeta compartida y abrilo desde cualquier app de archivos:
```bash
termux-setup-storage
cp nofollowback.txt ~/storage/downloads/
```
Después lo encontrás en la carpeta Downloads del teléfono.

**En iSH:** mismo `cat` o `less` que en Termux. iSH corre en un sandbox propio de iOS y no tiene forma fácil de sacar archivos hacia el Files app del sistema, así que si necesitás verlo fuera de la terminal la opción más simple es imprimirlo y copiarlo a mano, o mandártelo por algún lado (por ejemplo, subirlo a un gist o pastebin propio):
```sh
cat nofollowback.txt
```

## Por qué pide la cookie completa

Con solo `sessionid` y `csrftoken` Instagram te rechaza la sesión. Necesita también cosas como `mid` e `ig_did`, que son parte de cómo detectan bots (la `mid` en particular es de Akamai). Por eso el script valida que estén esos campos antes de arrancar y te avisa si falta alguno.

## Notas

- La cookie vive solo en memoria mientras corre el script — no se escribe a disco ni se manda a ningún lado que no sea Instagram.
- Es la API interna de Instagram (la misma que usa la app), así que si Instagram cambia algo de su lado el script puede dejar de andar. No hay garantía de que siga funcionando para siempre.
- Automatizar pedidos así puede chocar con los términos de uso de Instagram, así que es cosa tuya usarlo con criterio y en tu propia cuenta — no para stalkear cuentas ajenas ni nada por el estilo.
- En cuentas con muchos seguidores puede tardar un rato, es normal.

## Licencia

MIT — hacé lo que quieras con el código, sin garantías de que funcione para siempre (ver nota arriba sobre la API de Instagram).
