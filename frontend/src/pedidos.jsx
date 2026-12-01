import React, {useState} from "react";
import {api} from "./api";
import {Estado, pesos, useLista} from "./ui";
const siguientes = {"Pendiente":"En preparación","En preparación":"Listo","Listo":"Entregado"};
export default function Pedidos({encargado=false}) {
  const [filtro, filtrar] = useState("");
  const [version, actualizar] = useState(0);
  const [ocupado, busy] = useState(false);
  const [aviso, set] = useState("");
  const lista = useLista("pedidos/" + (filtro ? "?estado="+encodeURIComponent(filtro) : ""), version);
  async function actuar(p) {
    if (!encargado && !window.confirm("¿Cancelar el pedido #" + p.id + "?")) return;
    busy(true); set("Actualizando pedido…");
    try {
      const fin = encargado ? "avanzar" : "cancelar";
      const body = encargado ? {estado:siguientes[p.estado]} : {};
      const nuevo = await api("pedidos/"+p.id+"/"+fin+"/", "POST", body);
      set("Pedido #" + p.id + " · " + nuevo.estado); actualizar(v=>v+1);
    } catch (err) { set(err.message); } finally { busy(false); }
  }
  return <><h1>{encargado ? "Pedidos del día" : "Mis pedidos"}</h1>
    {encargado && <label>Estado<select value={filtro} onChange={e=>filtrar(e.target.value)}><option value="">Todos</option>
    {[...Object.keys(siguientes),"Entregado","Cancelado"].map(x=><option key={x}>{x}</option>)}</select></label>}
    <p role="status">{aviso}</p><Estado lista={lista}/>{lista.items.map(p=><article key={p.id}>
    <small>{new Date(p.fecha).toLocaleDateString("es-CL",{timeZone:"America/Santiago"})} · {p.estado}</small>
    <h2>Pedido #{p.id} · Retiro {p.hora_retiro.slice(0,5)}</h2>{encargado && <p>{p.cliente_nombre}</p>}
    <ul>{p.detalles.map(d=><li key={d.producto}>{d.cantidad} × {d.nombre} · {pesos(d.subtotal)}</li>)}</ul>
    {p.observacion && <p>{p.observacion}</p>}<p>Total · {pesos(p.total)}</p>
    {(encargado ? siguientes[p.estado] : p.estado==="Pendiente") && <button disabled={ocupado} onClick={()=>actuar(p)}>
      {encargado ? "Pasar a " + siguientes[p.estado] : "Cancelar pedido"}</button>}</article>)}</>;
}
