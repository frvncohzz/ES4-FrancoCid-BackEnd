import React, {useState} from "react";
import {api} from "./api";
import {pesos} from "./ui";
export default function Carrito({carrito, cambiar, vaciar}) {
  const [aviso, set] = useState("");
  const [ocupado, busy] = useState(false);
  async function confirmar(e) {
    e.preventDefault();
    if (ocupado || !carrito.length) return;
    const datos = Object.fromEntries(new FormData(e.currentTarget));
    busy(true); set("Confirmando pedido…");
    try {
      const pedido = await api("pedidos/", "POST", {...datos, productos:carrito.map(p=>({producto:p.id,cantidad:p.cantidad}))});
      vaciar(); set("Pedido #" + pedido.id + " confirmado. Total: " + pesos(pedido.total) + ".");
    } catch (err) { set(err.message); } finally { busy(false); }
  }
  return <><h1>Mi carrito</h1><p role="status">{aviso}</p>{carrito.length ? <form onSubmit={confirmar}><fieldset disabled={ocupado}>
    {carrito.map(p=><article key={p.id}><h2>{p.nombre}</h2><p>{pesos(p.precio)} por unidad</p>
    <label>Unidades de {p.nombre}<input type="number" min="1" max="10" value={p.cantidad}
    onChange={e=>set(e.target.value === "" || Number(e.target.value) < 1
      ? "Usa al menos una unidad o pulsa Quitar." : cambiar(p,Number(e.target.value)) || "Cantidad actualizada.")}/></label>
    <button type="button" onClick={()=>{cambiar(p,0);set("Producto retirado.");}}>Quitar</button></article>)}
    <button type="button" onClick={()=>{vaciar();set("Carrito vaciado.");}}>Vaciar carrito</button>
    <h2>Total estimado · {pesos(carrito.reduce((s,p)=>s+p.precio*p.cantidad,0))}</h2>
    <label>Hora de retiro de hoy<input type="time" name="hora_retiro" min="08:00" max="18:00" required/></label>
    <label>Observación (opcional)<textarea name="observacion"/></label><button>Confirmar pedido</button></fieldset></form> :
    <p>Tu carrito está vacío.</p>}</>;
}
