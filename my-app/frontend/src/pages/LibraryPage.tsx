import UploadArea from "../components/UploadArea";
import FileList from "../components/FileList";
import CourseSelector from "../components/CourseSelector";
import { useApp } from "../store";

export default function LibraryPage() {
  const { selectedCourse, courses } = useApp();
  const currentCourse = courses.find(c => c.id === selectedCourse);

  return (
    <div className="p-6 space-y-8">
      <CourseSelector />
      
      {selectedCourse && currentCourse ? (
        <>
          <div className="border-t border-white/20 pt-8">
            <h2 className="text-2xl font-bold text-white mb-6">
              📚 {currentCourse.name}
            </h2>
            
            {/* Apuntes */}
            <section className="mb-8">
              <h3 className="text-xl font-bold text-white mb-4">Apuntes</h3>
              <UploadArea section="apuntes" />
              <FileList section="apuntes" />
            </section>

            {/* Syllabus */}
            <section className="mb-8">
              <h3 className="text-xl font-bold text-white mb-4">Syllabus</h3>
              <UploadArea section="syllabus" />
              <FileList section="syllabus" />
            </section>

            {/* Contenido */}
            <section className="mb-8">
              <h3 className="text-xl font-bold text-white mb-4">Contenido</h3>
              <UploadArea section="contenido" />
              <FileList section="contenido" />
            </section>

            {/* Guías */}
            <section className="mb-8">
              <h3 className="text-xl font-bold text-white mb-4">Guías</h3>
              <UploadArea section="guias" />
              <FileList section="guias" />
            </section>

            {/* Pruebas */}
            <section className="mb-8">
              <h3 className="text-xl font-bold text-white mb-4">Pruebas</h3>
              <UploadArea section="pruebas" />
              <FileList section="pruebas" />
            </section>
          </div>
        </>
      ) : (
        <div className="text-center py-12">
          <p className="text-white/60 text-lg">
            Selecciona un curso para comenzar a organizar tus archivos
          </p>
        </div>
      )}
    </div>
  );
}
