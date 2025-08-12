import { useState } from "react";
import { useApp } from "../store";

export default function CourseSelector() {
  const { courses, selectedCourse, addCourse, selectCourse, deleteCourse } = useApp();
  const [showAddForm, setShowAddForm] = useState(false);
  const [newCourseName, setNewCourseName] = useState("");
  const [showDeleteConfirm, setShowDeleteConfirm] = useState<string | null>(null);

  const handleAddCourse = (e: React.FormEvent) => {
    e.preventDefault();
    if (newCourseName.trim()) {
      addCourse(newCourseName.trim());
      setNewCourseName("");
      setShowAddForm(false);
    }
  };

  const handleDeleteCourse = (courseId: string) => {
    deleteCourse(courseId);
    setShowDeleteConfirm(null);
  };

  return (
    <div className="mb-8">
      <h1 className="text-3xl font-bold text-white mb-6">Biblioteca de Cursos</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
        {/* Botón para agregar nuevo curso */}
        <div 
          className="border-2 border-dashed border-white/30 rounded-xl p-6 flex flex-col items-center justify-center cursor-pointer hover:border-white/50 hover:bg-white/5 transition-all min-h-[120px]"
          onClick={() => setShowAddForm(true)}
        >
          <div className="w-12 h-12 border-2 border-white/50 rounded-full flex items-center justify-center mb-3">
            <span className="text-2xl text-white/70">+</span>
          </div>
          <p className="text-white/70 text-sm font-medium">Agregar Curso</p>
        </div>

        {/* Lista de cursos existentes */}
        {courses.map((course) => (
          <div
            key={course.id}
            className={`rounded-xl p-6 transition-all min-h-[120px] flex flex-col justify-between relative group ${
              selectedCourse === course.id
                ? "bg-blue-600 border-2 border-blue-400"
                : "bg-white/10 border-2 border-white/20 hover:bg-white/15 hover:border-white/30"
            }`}
          >
            {/* Botón de eliminar */}
            <button
              onClick={(e) => {
                e.stopPropagation();
                setShowDeleteConfirm(course.id);
              }}
              className="absolute top-2 right-2 w-6 h-6 bg-red-600 hover:bg-red-700 rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity"
              title="Eliminar curso"
            >
              <span className="text-white text-sm">×</span>
            </button>
            
            {/* Contenido del curso */}
            <div 
              className="cursor-pointer flex-1 flex flex-col justify-center"
              onClick={() => selectCourse(course.id)}
            >
              <h3 className="text-white font-semibold text-lg mb-2">{course.name}</h3>
              <p className="text-white/60 text-xs">
                Creado: {new Date(course.createdAt).toLocaleDateString()}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* Modal para agregar curso */}
      {showAddForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-gray-800 rounded-xl p-6 w-full max-w-md mx-4">
            <h3 className="text-xl font-bold text-white mb-4">Agregar Nuevo Curso</h3>
            <form onSubmit={handleAddCourse}>
              <input
                type="text"
                value={newCourseName}
                onChange={(e) => setNewCourseName(e.target.value)}
                placeholder="Nombre del curso"
                className="w-full px-4 py-3 bg-gray-700 text-white rounded-lg border border-gray-600 focus:border-blue-500 focus:outline-none mb-4"
                autoFocus
              />
              <div className="flex gap-3">
                <button
                  type="submit"
                  className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-medium py-3 px-4 rounded-lg transition"
                >
                  Crear Curso
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setShowAddForm(false);
                    setNewCourseName("");
                  }}
                  className="flex-1 bg-gray-600 hover:bg-gray-700 text-white font-medium py-3 px-4 rounded-lg transition"
                >
                  Cancelar
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal de confirmación para eliminar curso */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-gray-800 rounded-xl p-6 w-full max-w-md mx-4">
            <h3 className="text-xl font-bold text-white mb-4">Eliminar Curso</h3>
            <p className="text-white/80 mb-6">
              ¿Estás seguro de que quieres eliminar este curso? Esta acción también eliminará todos los archivos asociados y no se puede deshacer.
            </p>
            <div className="flex gap-3">
              <button
                onClick={() => handleDeleteCourse(showDeleteConfirm)}
                className="flex-1 bg-red-600 hover:bg-red-700 text-white font-medium py-3 px-4 rounded-lg transition"
              >
                Eliminar
              </button>
              <button
                onClick={() => setShowDeleteConfirm(null)}
                className="flex-1 bg-gray-600 hover:bg-gray-700 text-white font-medium py-3 px-4 rounded-lg transition"
              >
                Cancelar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
