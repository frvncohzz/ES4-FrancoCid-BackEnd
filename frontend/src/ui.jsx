import React, {useEffect, useState} from "react";
import {listar} from "./api";
export const pesos = valor => "$" + Number(valor).toLocaleString("de-DE");
export function useLista(path, version = 0) {
  const [estado, set] = useState({items: [], carga: true, error: ""});
  useEffect(() => {
    let vigente = true;
    set({items: [], carga: true, error: ""});
    listar(path).then(items => vigente && set({items, carga:false, error:""}))
      .catch(e => vigente && set({items:[], carga:false, error:e.message}));
    return () => { vigente = false; };
  }, [path, version]);
  return estado;
}
export function Estado({lista}) {
  return <p role="status">{lista.carga ? "Cargando…" : lista.error || (lista.items.length ? "" : "Sin resultados.")}</p>;
}
