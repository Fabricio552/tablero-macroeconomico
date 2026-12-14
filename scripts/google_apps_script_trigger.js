/**
 * Disparador puntual (Lun-Vie ~18:30 UY) para el Tablero Macroeconómico en GitHub Actions.
 *
 * Pasos de instalación en https://script.google.com/ :
 * 1. Crear proyecto nuevo y pegar este archivo completo.
 * 2. Ir a "Configuración del proyecto" (ícono de engranaje) -> "Propiedades de secuencia de comandos"
 *    y agregar propiedad:
 *      - Propiedad: GITHUB_TOKEN
 *      - Valor:     tu Fine-Grained Personal Access Token de GitHub (permiso Actions: Read and write)
 * 3. Arriba en el editor, seleccionar la función `instalarTriggerDiario` y tocar "Ejecutar" (una sola vez).
 *    (Google pedirá autorizar permisos de URL externa y disparadores).
 * 4. Para probar hoy mismo sin esperar al lunes a las 18:30, seleccionar `probarDisparoManual` y tocar "Ejecutar".
 */

const GITHUB_OWNER = "Fabricio552";
const GITHUB_REPO = "tablero-macroeconomico";
const WORKFLOW_FILE = "update_macro.yml";
const TARGET_REF = "main";
const TIMEZONE_UY = "America/Montevideo";

function _dispatchGitHubWorkflow() {
  const token = PropertiesService.getScriptProperties().getProperty("GITHUB_TOKEN");
  if (!token || !token.trim()) {
    throw new Error(
      "Falta la propiedad GITHUB_TOKEN en Configuración del proyecto -> Propiedades de secuencia de comandos."
    );
  }

  const url =
    "https://api.github.com/repos/" +
    GITHUB_OWNER +
    "/" +
    GITHUB_REPO +
    "/actions/workflows/" +
    WORKFLOW_FILE +
    "/dispatches";

  const response = UrlFetchApp.fetch(url, {
    method: "post",
    headers: {
      Accept: "application/vnd.github+json",
      Authorization: "Bearer " + token.trim(),
      "X-GitHub-Api-Version": "2022-11-28",
    },
    contentType: "application/json",
    payload: JSON.stringify({ ref: TARGET_REF }),
    muteHttpExceptions: true,
  });

  const status = response.getResponseCode();
  if (status !== 204) {
    throw new Error("Error disparando GitHub Actions (HTTP " + status + "): " + response.getContentText());
  }

  Logger.log("Workflow disparado correctamente (HTTP 204) a las " + new Date().toISOString());
}

/**
 * Ejecutado automáticamente todos los días; filtra sábados (6) y domingos (7) en hora de Uruguay.
 */
function ejecutarSiEsDiaHabil() {
  const isoWeekday = Utilities.formatDate(new Date(), TIMEZONE_UY, "u");
  if (isoWeekday === "6" || isoWeekday === "7") {
    Logger.log("Fin de semana en Uruguay (día ISO " + isoWeekday + "): no se ejecuta.");
    return;
  }
  _dispatchGitHubWorkflow();
}

/**
 * Ejecutar manualmente desde el editor para probar hoy mismo (ignora si es sábado o domingo).
 */
function probarDisparoManual() {
  _dispatchGitHubWorkflow();
}

/**
 * Ejecutar UNA sola vez para crear el disparador diario cerca de las 18:30 (18:15-18:45 UY).
 */
function instalarTriggerDiario() {
  const triggers = ScriptApp.getProjectTriggers();
  for (let i = 0; i < triggers.length; i++) {
    if (triggers[i].getHandlerFunction() === "ejecutarSiEsDiaHabil") {
      ScriptApp.deleteTrigger(triggers[i]);
    }
  }

  ScriptApp.newTrigger("ejecutarSiEsDiaHabil")
    .timeBased()
    .everyDays(1)
    .atHour(18)
    .nearMinute(30)
    .inTimezone(TIMEZONE_UY)
    .create();

  Logger.log("Trigger instalado correctamente: Lun-Vie ~18:30 (" + TIMEZONE_UY + ").");
}
