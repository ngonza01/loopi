// Dirección del servidor Django al que se conecta la app.
// - Abierta desde el navegador (/app/ en local o en Render): usa el mismo servidor ("").
// - Instalada con Capacitor (Android/iOS): no hay servidor propio, se usa el de Render.
// Si el servicio de Render tiene otro nombre, cambiar SERVIDOR_NUBE.
const SERVIDOR_NUBE = "https://loopi-grupo10.onrender.com";

const ES_NATIVA = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());
const API_BASE = ES_NATIVA ? SERVIDOR_NUBE : "";
