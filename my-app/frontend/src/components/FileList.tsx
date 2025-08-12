import { SECTION_LABEL } from "../types.ts";
import type { FileMeta, SectionKey } from "../types.ts";
import { useApp } from "../store.ts";

function fmtSize(n: number) {
  if (n < 1024) return `${n} B`;
  if (n < 1024**2) return `${(n/1024).toFixed(1)} KB`;
  if (n < 1024**3) return `${(n/1024**2).toFixed(1)} MB`;
  return `${(n/1024**3).toFixed(1)} GB`;
}

export default function FileList({ section }: { section: SectionKey }) {
  const { files, removeFile, clearSection, selectedCourse } = useApp();
  const list = files
    .filter(f => f.section === section && f.courseId === selectedCourse)
    .sort((a,b)=>b.addedAt-a.addedAt);

  return (
    <div className="mt-4">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-white font-semibold">{SECTION_LABEL[section]}</h3>
        {list.length > 0 && (
          <button
            className="text-xs px-3 py-1 rounded-lg bg-red-600 hover:bg-red-700 text-white"
            onClick={() => clearSection(section)}
          >
            Vaciar sección
          </button>
        )}
      </div>

      {list.length === 0 ? (
        <p className="text-white/60 text-sm">No hay archivos aún.</p>
      ) : (
        <ul className="space-y-2">
          {list.map((f: FileMeta) => (
            <li key={f.id} className="bg-white/5 rounded-xl px-3 py-2 flex items-center justify-between">
              <div>
                <p className="text-white">{f.name}</p>
                <p className="text-xs text-white/60">
                  {fmtSize(f.size)} • {new Date(f.addedAt).toLocaleString()}
                </p>
              </div>
              <button
                className="text-xs px-2 py-1 rounded-md bg-white/10 hover:bg-white/20 text-white"
                onClick={() => removeFile(f.id)}
              >
                Quitar
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
