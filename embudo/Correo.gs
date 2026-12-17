/**
 * Central Analítica · Embudo desde Gmail (opcional)
 *
 * Agregalo como un segundo archivo en el mismo Apps Script, después de instalar Codigo.gs.
 * Cada correo al que le pongás la etiqueta "ticket" entra al embudo como una fila más,
 * y la etiqueta cambia a "ticket-registrado".
 *
 * Al agregar este archivo, Google va a pedir permiso para leer y etiquetar tu Gmail.
 * Si no querés dar ese permiso, no lo agregués: el formulario funciona igual sin él.
 */

const CORREO = {
  ETIQUETA: 'ticket',
  ETIQUETA_LISTO: 'ticket-registrado',
  MAX_TEXTO: 600,
  MAX_POR_CORRIDA: 20,
};

/** Se corre una sola vez. Crea las etiquetas y revisa el correo cada 15 minutos. */
function activarCorreo() {
  if (!GmailApp.getUserLabelByName(CORREO.ETIQUETA)) GmailApp.createLabel(CORREO.ETIQUETA);
  if (!GmailApp.getUserLabelByName(CORREO.ETIQUETA_LISTO)) GmailApp.createLabel(CORREO.ETIQUETA_LISTO);
  const yaExiste = ScriptApp.getProjectTriggers().some(function (t) {
    return t.getHandlerFunction() === 'revisarCorreo';
  });
  if (!yaExiste) ScriptApp.newTrigger('revisarCorreo').timeBased().everyMinutes(15).create();
}

/** Pasa al embudo los correos con la etiqueta "ticket". */
function revisarCorreo() {
  const etiqueta = GmailApp.getUserLabelByName(CORREO.ETIQUETA);
  const hoja = hojaDeRespuestas_();
  if (!etiqueta || !hoja) return;
  const listo = GmailApp.getUserLabelByName(CORREO.ETIQUETA_LISTO) || GmailApp.createLabel(CORREO.ETIQUETA_LISTO);
  const enc = encabezados_(hoja);

  etiqueta.getThreads(0, CORREO.MAX_POR_CORRIDA).forEach(function (hilo) {
    const mensaje = hilo.getMessages()[0];
    const texto = (hilo.getFirstMessageSubject() + ' | ' + mensaje.getPlainBody())
      .replace(/\s+/g, ' ')
      .slice(0, CORREO.MAX_TEXTO);

    const fila = enc.map(function () { return ''; });
    fila[0] = new Date();
    fila[enc.indexOf(CFG.PREGUNTA_PEDIDO)] = texto;
    fila[enc.indexOf(CFG.PREGUNTA_QUIEN)] = mensaje.getFrom();
    fila[enc.indexOf(CFG.PREGUNTA_CANAL)] = 'Correo';
    hoja.appendRow(fila);
    procesarFila_(hoja, hoja.getLastRow());

    hilo.removeLabel(etiqueta);
    hilo.addLabel(listo);
  });
}
