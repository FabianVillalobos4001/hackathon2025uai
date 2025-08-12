import { NavLink } from "react-router-dom";

const linkBase = "px-3 py-2 rounded-xl hover:bg-white/10 transition";
const active = "bg-white/10";

export default function Sidebar() {
  return (
    <aside className="w-64 p-4 bg-gray-900 text-white">
      <h2 className="text-lg font-semibold mb-4">Tu Biblioteca</h2>
      <nav className="flex flex-col gap-2">
        <NavLink to="/" end className={({isActive}) => `${linkBase} ${isActive ? active : ""}`}>Biblioteca</NavLink>
        <NavLink to="/chat" className={({isActive}) => `${linkBase} ${isActive ? active : ""}`}>Chat (Agentes)</NavLink>
      </nav>
      <div className="mt-6 text-xs text-white/70">
        <p>Secciones:</p>
        <ul className="list-disc ml-5 mt-1">
          <li>Apuntes</li>
          <li>Syllabus</li>
          <li>Contenido</li>
          <li>Guías</li>
          <li>Pruebas</li>
        </ul>
      </div>
    </aside>
  );
}
