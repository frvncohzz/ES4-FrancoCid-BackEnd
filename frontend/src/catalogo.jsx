import React, {useState} from "react";
import {Estado, pesos, useLista} from "./ui";

export default function Catalogo({carrito, cambiar}) {
  const [buscar, setBuscar] = useState("");
  const [categoria, setCategoria] = useState("");
  const [aviso, setAviso] = useState("");
  const categorias = useLista("categorias/");
  const params = new URLSearchParams({search:buscar});
  if (categoria) params.set("categoria", categoria);
  const productos = useLista("productos/?" + params);
  function agregar(p) {
    const actual = carrito.find(x => x.id === p.id)?.cantidad || 0;
    setAviso(cambiar(p, actual + 1) || p.nombre + " se agregó al carrito.");
  }
  return <><h1>Catálogo</h1><div className="filtros">
    <label>Buscar producto<input placeholder="Nombre o código" value={buscar} onChange={e=>setBuscar(e.target.value)}/></label>
    <label>Categoría<select value={categoria} onChange={e=>setCategoria(e.target.value)}><option value="">Todas</option>
    {categorias.items.map(c=><option key={c.id} value={c.id}>{c.nombre}</option>)}</select></label></div>
    <p role="status">{categorias.error || aviso}</p><Estado lista={productos}/><section className="grid">{productos.items.map(p=>
    <article key={p.id}><small>{p.categoria_nombre}</small><h2>{p.nombre}</h2><p>{pesos(p.precio)}</p>
    {p.stock ? <button onClick={()=>agregar(p)}>Agregar</button> : <strong>Agotado</strong>}</article>)}</section></>;
}
