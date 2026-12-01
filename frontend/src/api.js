const base = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api/";
const key = "fiores.jwt";
export const tokens = () => JSON.parse(sessionStorage.getItem(key) || "null");
export function guardar(pair) {
  if (pair) sessionStorage.setItem(key, JSON.stringify(pair));
  else {
    sessionStorage.removeItem(key);
    window.dispatchEvent(new Event("fiores:salir"));
  }
}
async function enviar(path, method, body, access) {
  const headers = { "Content-Type": "application/json" };
  if (access) headers.Authorization = "Bearer " + access;
  const res = await fetch(base + path, {method, headers, body: JSON.stringify(body)});
  const data = res.status === 204 ? null : await res.json().catch(() => ({}));
  if (!res.ok) {
    const error = new Error(data?.detail || Object.values(data || {}).flat().join(" ") || "Falló la petición.");
    error.fields = data;
    error.status = res.status;
    throw error;
  }
  return data;
}
let renovacion;
export async function api(path, method = "GET", body) {
  const anterior = tokens();
  try {
    return await enviar(path, method, body, anterior?.access);
  } catch (err) {
    if (err.status !== 401 || !anterior || path === "auth/login/") throw err;
    if (tokens()?.refresh !== anterior.refresh) throw err;
    if (tokens().access === anterior.access) {
      if (!renovacion) {
        renovacion = enviar("auth/refresh/", "POST", {refresh: anterior.refresh})
          .then(nuevo => { if (tokens()?.refresh === anterior.refresh) guardar({...anterior, ...nuevo}); })
          .catch(e => { if (tokens()?.refresh === anterior.refresh) guardar(null); throw e; })
          .finally(() => { renovacion = null; });
      }
      await renovacion;
    }
    if (tokens()?.refresh !== anterior.refresh) throw err;
    return enviar(path, method, body, tokens().access);
  }
}
export async function listar(path) {
  const items = [];
  for (let pagina = 1; ; pagina++) {
    const sep = path.includes("?") ? "&" : "?";
    const data = await api(path + sep + "page=" + pagina);
    items.push(...data.results);
    if (!data.next) return items;
  }
}
