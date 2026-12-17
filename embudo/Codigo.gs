/**
 * Central Analítica · Embudo de pedidos
 *
 * Va pegado en el Apps Script de un Google Sheet vacío (Extensiones > Apps Script).
 * Al instalar crea el formulario, lo enlaza a esta hoja y, por cada pedido que entra,
 * le pone número de entrada (E-0001...), un tipo sugerido y el estado "nuevo".
 *
 * Instrucciones paso a paso: embudo/LEEME.md
 */

const CFG = {
  TITULO_FORM: 'Central Analítica · Nuevo pedido',
  PREGUNTA_PEDIDO: '¿Qué piden?',
  PREGUNTA_QUIEN: '¿Quién lo pide?',
  PREGUNTA_CANAL: 'Canal',
  PREGUNTA_CUANDO: '¿Para cuándo?',
  CANALES: ['WhatsApp', 'Correo', 'Pasillo', 'Reunión', 'Otro'],
  COLUMNAS_EXTRA: ['Entrada', 'Tipo sugerido', 'Fecha límite', 'Estado'],
};

// Mismas reglas que python/ca.py (REGLAS_TIPO). Si cambiás una, cambiá la otra.
const REGLAS_TIPO = [
  ['gis', ['mapa', 'ruta', 'coordenad', 'kml', 'geo', 'ubicac', 'cluster', 'transporte']],
  ['dashboard', ['tablero', 'dashboard', 'panel', 'visualiz']],
  ['proyeccion', ['proyecc', 'proyectar', 'proyecta', 'estim', 'pronost', 'inferi', 'predic', 'modelo']],
  ['documento', ['informe', 'documento', 'resumen', 'correo', 'presentac', 'minuta', 'redact', 'ejecutiv']],
  ['sql', ['cuanto', 'cuanta', 'lista', 'cruce', 'cruzar', 'conteo', 'total', 'consulta', 'query', 'base', 'excel', 'dato']],
];

/** Menú en la hoja, para no tener que abrir el editor. */
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Central Analítica')
    .addItem('Instalar embudo', 'instalar')
    .addItem('Ver enlaces del formulario', 'verEnlaces')
    .addToUi();
}

/** Se corre una sola vez. Crea el formulario, lo enlaza a esta hoja y activa el disparador. */
function instalar() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const props = PropertiesService.getDocumentProperties();
  if (props.getProperty('FORM_ID')) {
    throw new Error('El embudo ya está instalado en esta hoja. Usá "Ver enlaces del formulario".');
  }

  const form = FormApp.create(CFG.TITULO_FORM);
  form.setDescription('Registro rápido de un pedido que llegó por WhatsApp, correo o en persona.');
  form.addParagraphTextItem().setTitle(CFG.PREGUNTA_PEDIDO).setRequired(true);
  form.addTextItem().setTitle(CFG.PREGUNTA_QUIEN).setRequired(true);
  form.addMultipleChoiceItem().setTitle(CFG.PREGUNTA_CANAL).setChoiceValues(CFG.CANALES).setRequired(true);
  form.addDateItem().setTitle(CFG.PREGUNTA_CUANDO);
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  props.setProperty('FORM_ID', form.getId());

  // La hoja de respuestas puede tardar unos segundos en aparecer.
  let hoja = null;
  for (let intento = 0; intento < 15 && !hoja; intento++) {
    SpreadsheetApp.flush();
    Utilities.sleep(1000);
    hoja = hojaDeRespuestas_();
  }
  if (!hoja) {
    throw new Error('El formulario se creó, pero todavía no aparece su hoja de respuestas. Esperá un minuto y corré terminarInstalacion().');
  }
  prepararHoja_(hoja);
  activarDisparador_(ss);
  verEnlaces();
}

/** Solo si instalar() avisó que la hoja de respuestas no había aparecido. */
function terminarInstalacion() {
  const hoja = hojaDeRespuestas_();
  if (!hoja) throw new Error('Todavía no aparece la hoja de respuestas del formulario.');
  prepararHoja_(hoja);
  activarDisparador_(SpreadsheetApp.getActiveSpreadsheet());
  verEnlaces();
}

/** Escribe los enlaces del formulario en la pestaña "Enlaces". */
function verEnlaces() {
  const id = PropertiesService.getDocumentProperties().getProperty('FORM_ID');
  if (!id) throw new Error('El embudo todavía no está instalado.');
  const form = FormApp.openById(id);
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const hoja = ss.getSheetByName('Enlaces') || ss.insertSheet('Enlaces');
  hoja.clear();
  hoja.getRange(1, 1, 3, 2).setValues([
    ['Formulario para registrar pedidos (guardalo en la pantalla de inicio del teléfono)', form.getPublishedUrl()],
    ['Editar el formulario', form.getEditUrl()],
    ['Último número de entrada', PropertiesService.getDocumentProperties().getProperty('ULTIMA_ENTRADA') || '0'],
  ]);
  hoja.autoResizeColumn(1);
  Logger.log('Formulario: ' + form.getPublishedUrl());
}

/** Disparador: corre cada vez que se envía el formulario. */
function alEnviar(e) {
  procesarFila_(e.range.getSheet(), e.range.getRow());
}

/** Pone entrada, tipo sugerido, fecha límite y estado a una fila que aún no los tiene. */
function procesarFila_(hoja, fila) {
  const candado = LockService.getDocumentLock();
  candado.waitLock(30000);
  try {
    const enc = encabezados_(hoja);
    const col = function (nombre) {
      const i = enc.indexOf(nombre);
      if (i < 0) throw new Error('No encuentro la columna "' + nombre + '".');
      return i + 1;
    };
    if (hoja.getRange(fila, col('Entrada')).getValue()) return;

    const pedido = String(hoja.getRange(fila, col(CFG.PREGUNTA_PEDIDO)).getValue() || '');
    const cuando = hoja.getRange(fila, col(CFG.PREGUNTA_CUANDO)).getValue();
    const zona = hoja.getParent().getSpreadsheetTimeZone();
    const esFecha = Object.prototype.toString.call(cuando) === '[object Date]';
    const limite = esFecha ? Utilities.formatDate(cuando, zona, 'yyyy-MM-dd') : '';

    const props = PropertiesService.getDocumentProperties();
    const n = Number(props.getProperty('ULTIMA_ENTRADA') || 0) + 1;
    props.setProperty('ULTIMA_ENTRADA', String(n));

    hoja.getRange(fila, col('Entrada')).setValue(numeroDeEntrada(n));
    hoja.getRange(fila, col('Tipo sugerido')).setValue(clasificar(pedido));
    hoja.getRange(fila, col('Fecha límite')).setValue(limite);
    hoja.getRange(fila, col('Estado')).setValue('nuevo');
  } finally {
    candado.releaseLock();
  }
}

function prepararHoja_(hoja) {
  const enc = encabezados_(hoja);
  if (enc.indexOf('Entrada') >= 0) return;
  const inicio = hoja.getLastColumn() + 1;
  const n = CFG.COLUMNAS_EXTRA.length;
  if (hoja.getMaxColumns() < inicio + n - 1) {
    hoja.insertColumnsAfter(hoja.getMaxColumns(), inicio + n - 1 - hoja.getMaxColumns());
  }
  // Texto plano: así la fecha límite no cambia de formato al descargar el CSV.
  hoja.getRange(1, inicio, hoja.getMaxRows(), n).setNumberFormat('@');
  hoja.getRange(1, inicio, 1, n).setValues([CFG.COLUMNAS_EXTRA]).setFontWeight('bold');
  hoja.setFrozenRows(1);
}

function activarDisparador_(ss) {
  const yaExiste = ScriptApp.getProjectTriggers().some(function (t) {
    return t.getHandlerFunction() === 'alEnviar';
  });
  if (!yaExiste) ScriptApp.newTrigger('alEnviar').forSpreadsheet(ss).onFormSubmit().create();
}

function hojaDeRespuestas_() {
  const ss = SpreadsheetApp.openById(SpreadsheetApp.getActiveSpreadsheet().getId());
  const hojas = ss.getSheets().filter(function (h) { return h.getFormUrl(); });
  return hojas.length ? hojas[0] : null;
}

function encabezados_(hoja) {
  return hoja.getRange(1, 1, 1, hoja.getLastColumn()).getValues()[0].map(String);
}

// --- Funciones puras (sin servicios de Google) --------------------------------

function numeroDeEntrada(n) {
  return 'E-' + String(n).padStart(4, '0');
}

function sinTildes(texto) {
  return String(texto).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
}

/** Tipo sugerido para un pedido. Gana la primera regla que coincide. */
function clasificar(texto) {
  const palabras = sinTildes(texto).match(/[a-z0-9]+/g) || [];
  for (let i = 0; i < REGLAS_TIPO.length; i++) {
    const tipo = REGLAS_TIPO[i][0];
    const claves = REGLAS_TIPO[i][1];
    const coincide = palabras.some(function (p) {
      return claves.some(function (c) { return p.indexOf(c) === 0; });
    });
    if (coincide) return tipo;
  }
  return 'por_clasificar';
}
