import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listarProyectos } from "../api";

function badgeClase(prioridad) {
  const p = (prioridad || "").toLowerCase();
  if (p === "crítica" || p === "critica") return "critica";
  if (p === "alta") return "alta";
  if (p === "media") return "media";
  if (p === "baja") return "baja";
  return "informativa";
}

function formatearFecha(iso) {
  if (!iso) return "Sin registro";
  const d = new Date(iso);
  return d.toLocaleDateString("es-CL", { day: "2-digit", month: "short", year: "numeric" });
}

export default function Home() {
  const [proyectos, setProyectos] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [busqueda, setBusqueda] = useState("");
  const [filtroPrioridad, setFiltroPrioridad] = useState("Todas");

  useEffect(() => {
    listarProyectos()
      .then(setProyectos)
      .catch((e) => setError(e.message))
      .finally(() => setCargando(false));
  }, []);

  const filtrados = proyectos.filter((p) => {
    const coincideTexto =
      p.nombre.toLowerCase().includes(busqueda.toLowerCase()) ||
      p.boletin.toLowerCase().includes(busqueda.toLowerCase());
    const coincidePrioridad = filtroPrioridad === "Todas" || p.prioridad_monitoreo === filtroPrioridad;
    return coincideTexto && coincidePrioridad;
  });

  return (
    <>
      <div className="buscador">
        <input
          type="text"
          placeholder="Buscar por nombre o boletín..."
          value={busqueda}
          onChange={(e) => setBusqueda(e.target.value)}
        />
        <select value={filtroPrioridad} onChange={(e) => setFiltroPrioridad(e.target.value)}>
          <option>Todas</option>
          <option>Crítica</option>
          <option>Alta</option>
          <option>Media</option>
          <option>Baja</option>
        </select>
      </div>

      {cargando && <p className="vacio">Cargando proyectos...</p>}
      {error && <p className="vacio">No se pudo conectar con el backend: {error}</p>}

      {!cargando && !error && (
        <div className="lista-proyectos">
          {filtrados.length === 0 && <p className="vacio">No hay proyectos que coincidan con la búsqueda.</p>}
          {filtrados.map((p) => (
            <Link to={`/proyectos/${p.id}`} className="tarjeta-proyecto" key={p.id}>
              <div className="info">
                <h3>{p.nombre}</h3>
                <div className="boletin">Boletín {p.boletin}</div>
                <div className="estado">{p.estado_actual || "Estado no disponible"}</div>
              </div>
              <div className="meta-derecha">
                <span className={`badge ${badgeClase(p.prioridad_monitoreo)}`}>
                  {p.prioridad_monitoreo || "Sin prioridad"}
                </span>
                <div className="fecha">Última revisión: {formatearFecha(p.fecha_ultima_revision)}</div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </>
  );
}
