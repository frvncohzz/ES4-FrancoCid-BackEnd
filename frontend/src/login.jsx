import React, {useState} from "react";
import {api, guardar} from "./api";
export default function Login({entrar}) {
  const [mensaje, set] = useState("");
  const [ocupado, busy] = useState(false);
  async function enviar(e) {
    e.preventDefault(); busy(true); set("Iniciando sesión…");
    const datos = Object.fromEntries(new FormData(e.currentTarget));
    try {
      guardar(await api("auth/login/", "POST", datos));
      entrar(await api("me/"));
    } catch (err) { set(err.status === 401 ? "Usuario o contraseña incorrectos." : err.message); }
    finally { busy(false); }
  }
  return <main className="login"><form onSubmit={enviar}><span className="marca">Cafetería Fiores</span>
    <h1>Iniciar sesión</h1><label>Usuario<input name="username" autoComplete="username" required/></label>
    <label>Contraseña<input name="password" type="password" autoComplete="current-password" required/></label>
    <button disabled={ocupado}>Entrar</button><p role="status">{mensaje}</p></form></main>;
}
