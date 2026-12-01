import React, {useState, useEffect} from "react";
import {createRoot} from "react-dom/client";
import {BrowserRouter, Routes, Route, NavLink, Navigate} from "react-router-dom";
import {api, guardar, tokens} from "./api";
import Login from "./login";
import Catalogo from "./catalogo";
import Carrito from "./carrito";
import Pedidos from "./pedidos";
import Productos from "./productos";
import "./style.css";

function Panel({user}) {
  const encargado = user.rol === "encargado";
  const clave = "fiores.carrito." + user.id;
  const [carrito, setCarrito] = useState(()=>JSON.parse(sessionStorage.getItem(clave) || "[]"));
  const unidades = carrito.reduce((s,p)=>s+p.cantidad,0);
  function guardarCarrito(items) { sessionStorage.setItem(clave, JSON.stringify(items)); setCarrito(items); }
  function cambiar(p,cantidad) {
    if (!Number.isInteger(cantidad) || cantidad < 0 || cantidad > p.stock) return "Revisa la cantidad y el stock disponible.";
    const resto = carrito.filter(x=>x.id !== p.id);
    if (resto.reduce((s,x)=>s+x.cantidad, cantidad)>10) return "El pedido admite hasta 10 unidades.";
    guardarCarrito(cantidad ? [...resto,{...p,cantidad}] : resto);
  }
  const denegado = <><h1>Acceso denegado</h1><p>Tu rol no tiene permiso para esta sección.</p></>;
  const inicio = encargado ? "/encargado/pedidos" : "/catalogo";
  return <><header><strong className="marca">Cafetería Fiores</strong><nav>{encargado ?
    <><NavLink to="/encargado/pedidos">Pedidos del día</NavLink><NavLink to="/encargado/productos">Productos</NavLink></> :
    <><NavLink to="/catalogo">Catálogo</NavLink><NavLink to="/carrito">Carrito ({unidades})</NavLink><NavLink to="/pedidos">Mis pedidos</NavLink></>}</nav>
    <span>{user.username} · {user.rol}</span><button onClick={()=>{sessionStorage.removeItem(clave);guardar(null);}}>Cerrar sesión</button></header>
    <main><Routes>
    <Route path="/catalogo" element={encargado ? denegado : <Catalogo {...{carrito,cambiar}}/>}/>
    <Route path="/carrito" element={encargado ? denegado : <Carrito {...{carrito,cambiar}} vaciar={()=>guardarCarrito([])}/>}/>
    <Route path="/pedidos" element={encargado ? denegado : <Pedidos/>}/>
    <Route path="/encargado/productos" element={encargado ? <Productos/> : denegado}/>
    <Route path="/encargado/pedidos" element={encargado ? <Pedidos encargado/> : denegado}/>
    <Route path="*" element={<Navigate to={inicio} replace/>}/></Routes></main></>;
}

function App() {
  const [usuario, entrar] = useState(null);
  const [carga, busy] = useState(!!tokens());
  useEffect(()=>{
    const salir = ()=>entrar(null);
    window.addEventListener("fiores:salir",salir);
    if (tokens()) api("me/").then(entrar).catch(()=>guardar(null)).finally(()=>busy(false));
    return ()=>window.removeEventListener("fiores:salir",salir);
  },[]);
  if (carga) return <main role="status">Verificando sesión…</main>;
  return usuario ? <Panel key={usuario.id} user={usuario}/> : <Routes>
    <Route path="/login" element={<Login entrar={entrar}/>}/><Route path="*" element={<Navigate to="/login" replace/>}/></Routes>;
}
createRoot(document.getElementById("root")).render(<BrowserRouter><App/></BrowserRouter>);
