import { create } from "zustand";
import type { FileMeta, SectionKey, Course } from "./types";
import { loadAll, saveAll } from "./lib/local.ts";

type State = {
  files: FileMeta[];
  courses: Course[];
  selectedCourse: string | null;
  getSelectedCourse: () => Course | null;
  addCourse: (name: string) => void;
  selectCourse: (courseId: string) => void;
  deleteCourse: (courseId: string) => void;
  addFiles: (files: Omit<FileMeta, "id" | "addedAt" | "courseId">[] & { name: string; size: number; type: string; section: SectionKey }[]) => void;
  removeFile: (id: string) => void;
  clearSection: (section: SectionKey) => void;
};

function uid() {
  return Math.random().toString(36).slice(2) + Date.now().toString(36);
}

export const useApp = create<State>((set, get) => ({
  files: loadAll("files") || [],
  courses: loadAll("courses") || [],
  selectedCourse: localStorage.getItem("selectedCourse") || null,
  
  getSelectedCourse: () => {
    const { courses, selectedCourse } = get();
    if (!selectedCourse) return null;
    return courses.find(course => course.id === selectedCourse) || null;
  },
  
  addCourse: (name) => {
    const newCourse: Course = {
      id: uid(),
      name,
      createdAt: Date.now(),
    };
    const nextCourses = [...get().courses, newCourse];
    saveAll("courses", nextCourses);
    set({ courses: nextCourses, selectedCourse: newCourse.id });
    localStorage.setItem("selectedCourse", newCourse.id);
  },
  
  selectCourse: (courseId) => {
    set({ selectedCourse: courseId });
    localStorage.setItem("selectedCourse", courseId);
  },
  
  deleteCourse: (courseId) => {
    const { courses, selectedCourse, files } = get();
    
    // Eliminar el curso
    const nextCourses = courses.filter(c => c.id !== courseId);
    saveAll("courses", nextCourses);
    
    // Eliminar todos los archivos asociados al curso
    const nextFiles = files.filter(f => f.courseId !== courseId);
    saveAll("files", nextFiles);
    
    // Si el curso eliminado era el seleccionado, deseleccionar
    const nextSelectedCourse = selectedCourse === courseId ? null : selectedCourse;
    if (nextSelectedCourse !== selectedCourse) {
      localStorage.setItem("selectedCourse", nextSelectedCourse || "");
    }
    
    set({ 
      courses: nextCourses, 
      files: nextFiles,
      selectedCourse: nextSelectedCourse 
    });
  },
  
  addFiles: (items) => {
    const { selectedCourse } = get();
    if (!selectedCourse) return;
    
    const mapped: FileMeta[] = items.map(it => ({
      id: uid(),
      name: it.name,
      size: it.size,
      type: it.type,
      section: it.section,
      courseId: selectedCourse,
      addedAt: Date.now(),
    }));
    const next = [...get().files, ...mapped];
    saveAll("files", next);
    set({ files: next });
  },
  
  removeFile: (id) => {
    const next = get().files.filter(f => f.id !== id);
    saveAll("files", next);
    set({ files: next });
  },
  
  clearSection: (section) => {
    const { selectedCourse } = get();
    const next = get().files.filter(f => !(f.section === section && f.courseId === selectedCourse));
    saveAll("files", next);
    set({ files: next });
  },
}));
