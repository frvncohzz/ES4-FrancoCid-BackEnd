import React, {useState} from "react";
import {api} from "./api";
import {Estado, pesos, useLista} from "./ui";

const vacio = {nombre:"",codigo:"",categoria:"",precio:"",stock:"",disponible:true};
export default function Productos() {
  const [form, editar] = useState(null);
  const [errores, erroresDe] = useState({});
  const [aviso, set] = useState("");
  const [ocupado, busy] = useState(false);
  const [version, actualizar] = useState(0);
  const lista = useLista("productos/",version);
  const categorias = useLista("categorias/");
  function abrir(p) { editar({...p}); erroresDe({}); set(""); }
  async function operar(p, borrar=false) {
    if (borrar && !window.confirm("¿Eliminar " + p.nombre + "?")) return;
    busy(true); erroresDe({}); set(borrar ? "Eliminando…" : "Guardando…");
    try {
      const path = "productos/" + (p.id ? p.id + "/" : "");
      await api(path, borrar ? "DELETE" : p.id ? "PATCH" : "POST", borrar ? undefined : p);
      editar(null); actualizar(v=>v+1); set(borrar ? "Producto eliminado." : "Producto guardado.");
    } catch (err) { erroresDe(err.fields || {}); set(err.message); } finally { busy(false); }
  }
  function props(campo) {
    return {value:form[campo], onChange:e=>editar({...form,[campo]:e.target.value}),"aria-invalid":!!errores[campo]};
  }
  function error(campo) { return errores[campo] && <span className="error">{[].concat(errores[campo]).join(" ")}</span>; }
  return <><h1>Gestión de productos</h1><button disabled={ocupado} onClick={()=>abrir(vacio)}>Nuevo producto</button>
    <p role="status">{aviso || categorias.error}</p>{form && <form noValidate onSubmit={e=>{e.preventDefault();operar(form);}}>
    <fieldset disabled={ocupado}><legend>{form.id ? "Editar producto" : "Crear producto"}</legend>
    {[["nombre","Nombre"],["codigo","Código"],["precio","Precio"],["stock","Stock"]].map(([k,t])=>
      <label key={k}>{t}<input type={["precio","stock"].includes(k)?"number":"text"} {...props(k)}/>{error(k)}</label>)}
    <label>Categoría<select {...props("categoria")}><option value="">Seleccionar</option>
    {categorias.items.map(c=><option key={c.id} value={c.id}>{c.nombre}</option>)}</select>{error("categoria")}</label>
    <label><input type="checkbox" checked={form.disponible} onChange={e=>editar({...form,disponible:e.target.checked})}/> Disponible{error("disponible")}</label>
    <button>Guardar</button> <button type="button" onClick={()=>editar(null)}>Cerrar</button></fieldset></form>}
    <Estado lista={lista}/><section className="grid">{lista.items.map(p=><article key={p.id}><small>{p.codigo} · {p.categoria_nombre}</small>
    <h2>{p.nombre}</h2><p>{pesos(p.precio)} · Stock {p.stock}{!p.disponible && " · Oculto"}</p>
    <button disabled={ocupado} onClick={()=>abrir(p)}>Editar</button> <button disabled={ocupado} onClick={()=>operar(p,true)}>Eliminar</button></article>)}</section></>;
}
