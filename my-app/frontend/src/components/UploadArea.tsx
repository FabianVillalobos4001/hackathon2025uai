import { useRef, useState } from "react";
import type { SectionKey } from "../types";
import { useApp } from "../store.ts";
import { uploadFile } from "../lib/api.ts";

type Props = { section: SectionKey };

export default function UploadArea({ section }: Props) {
  const { addFiles, selectedCourse, courses } = useApp();
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const inputRef = useRef<HTMLInputElement | null>(null);

  // Obtener el curso seleccionado completo
  const currentCourse = courses.find(c => c.id === selectedCourse);

  async function handleFiles(list: FileList) {
    if (!selectedCourse || !currentCourse) return;
    
    setUploading(true);
    
    try {
      const files = Array.from(list);
      
      for (const file of files) {
        console.log(`Subiendo archivo: ${file.name} al curso: ${currentCourse.name}`);
        
        // Subir archivo real al backend usando el nombre del curso
        const result = await uploadFile(file, currentCourse.name, section);
        
        console.log('Archivo subido exitosamente:', result);
        
        // Agregar a la UI local
        addFiles([{
          name: file.name,
          size: file.size,
          type: file.type,
          section,
        }] as any);
      }
      
      alert('Archivos subidos exitosamente al sistema RAG!');
      
    } catch (error) {
      console.error('Error subiendo archivos:', error);
      alert(`Error subiendo archivos: ${error}`);
    } finally {
      setUploading(false);
    }
  }

  if (!selectedCourse || !currentCourse) {
    return (
      <div className="border-2 border-dashed rounded-2xl p-6 text-center bg-gray-800/50 border-gray-600">
        <p className="text-gray-500">Selecciona un curso para subir archivos</p>
      </div>
    );
  }

  return (
    <div
      className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer 
        ${dragOver ? "bg-white/10 border-white/50" : "bg-white/5 border-white/20"}
        ${uploading ? "opacity-50 pointer-events-none" : ""}`}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault(); setDragOver(false);
        if (e.dataTransfer.files?.length) handleFiles(e.dataTransfer.files);
      }}
      onClick={() => !uploading && inputRef.current?.click()}
    >
      {uploading ? (
        <div>
          <p className="text-white/90 font-medium">Subiendo archivos al RAG...</p>
          <p className="text-xs text-white/60 mt-1">Por favor espera</p>
        </div>
      ) : (
        <div>
          <p className="text-white/90 font-medium">Suelta archivos aquí o haz click para seleccionar</p>
          <p className="text-xs text-white/60 mt-1">PDF, PPT, DOCX, TXT… (se subirán al sistema RAG)</p>
        </div>
      )}
      <input
        ref={inputRef}
        type="file"
        multiple
        className="hidden"
        onChange={(e) => e.target.files && handleFiles(e.target.files)}
        disabled={uploading}
      />
    </div>
  );
}
