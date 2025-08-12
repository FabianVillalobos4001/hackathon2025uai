// src/types.ts

export type SectionKey = "apuntes" | "syllabus" | "contenido" | "guias" | "pruebas";

export type Course = {
  id: string;
  name: string;
  createdAt: number;
};

export type FileMeta = {
  id: string;
  name: string;
  size: number;
  type: string;
  addedAt: number;   // epoch ms
  section: SectionKey;
  courseId: string;  // Nuevo campo para asociar archivos a cursos
};

export const SECTION_LABEL: Record<SectionKey, string> = {
  "apuntes": "Apuntes",
  "syllabus": "Syllabus",
  "contenido": "Contenido",
  "guias": "Guías",
  "pruebas": "Pruebas",
};
