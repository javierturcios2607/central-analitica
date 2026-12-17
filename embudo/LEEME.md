# Embudo: Google Form + Google Sheet

Un formulario de cuatro campos para anotar en veinte segundos lo que llega por WhatsApp, correo o pasillo. Cada pedido cae en el Sheet con su número de entrada (`E-0001`), un tipo sugerido y el estado `nuevo`.

El Sheet es la bandeja de entrada. El número de ticket (`T-AAAA-NNN`) se asigna después, en el repo, cuando el pedido pasa por el triage.

## Instalar (una sola vez, unos 5 minutos)

1. Creá un Google Sheet vacío (`sheets.new`) y ponele nombre, por ejemplo "Central Analítica · Embudo".
2. Menú **Extensiones > Apps Script**. Borrá lo que trae el editor, pegá todo el contenido de `Codigo.gs` y guardá.
3. En el editor, elegí la función `instalar` y dale **Ejecutar**. Google pide permiso la primera vez: es para crear el formulario y escribir en esta hoja.
4. Volvé al Sheet. Vas a ver una pestaña de respuestas con cuatro columnas nuevas al final (Entrada, Tipo sugerido, Fecha límite, Estado) y una pestaña **Enlaces** con el enlace del formulario.
5. Abrí ese enlace en el teléfono y agregalo a la pantalla de inicio.
6. Mandá un pedido de prueba y comprobá que la fila recibe `E-0001` y un tipo.

Si `instalar` avisa que la hoja de respuestas todavía no aparece, esperá un minuto y ejecutá `terminarInstalacion`.

## Pasar los pedidos al repo

1. En el Sheet, parado en la pestaña de respuestas: **Archivo > Descargar > Valores separados por comas (.csv)**.
2. En Antigravity: `/triage` y decile "revisá el embudo", o directo:

   ```
   python python/ca.py embudo --csv "C:\Users\USUARIO\Downloads\<archivo>.csv"
   ```

   Crea un ticket por cada entrada nueva y salta las que ya tienen ticket, así que podés descargar el CSV completo todas las veces que querás.

La columna **Estado** del Sheet es para vos: el repo no escribe de vuelta en el Sheet. El estado real de cada ticket lo da `python python/ca.py lista`.

## Correos (opcional)

`Correo.gs` hace que los correos con la etiqueta `ticket` de Gmail entren solos al embudo. Agregalo como un segundo archivo en el mismo Apps Script y ejecutá `activarCorreo` una vez. Pide permiso para leer y etiquetar tu Gmail; si no querés darlo, no lo agregués.

## Cambiar la clasificación

Las palabras clave están en `REGLAS_TIPO`, en `Codigo.gs` y en `python/ca.py`. Tienen que ser iguales en los dos archivos.

## Estado de las pruebas

La función `clasificar` y la numeración están probadas fuera de Google y dan lo mismo que `python/ca.py`. La instalación, el disparador y la lectura de correos se corrieron solo en un simulacro, con servicios de Google de mentira; contra Google de verdad todavía no. El pedido de prueba del paso 6 es esa comprobación.
