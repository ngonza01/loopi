// Service worker: guarda los archivos de la app para que abra aunque no haya internet.
// Primero intenta descargar (así siempre se ve la última versión) y las llamadas
// a la API nunca se guardan, porque los datos tienen que ser los actuales.
const CACHE = "loopi-v1";
const ARCHIVOS = ["index.html", "app.css", "app.js", "config.js", "manifest.json", "icono.svg"];

self.addEventListener("install", e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(ARCHIVOS))));
self.addEventListener("activate", e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
));
self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.pathname.startsWith("/api/")) return;
  e.respondWith(
    fetch(e.request)
      .then(r => { const copia = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copia)); return r; })
      .catch(() => caches.match(e.request))
  );
});
