#!/usr/bin/env python3
"""Script para probar la detección de secciones"""

def test_section_detection():
    """Probar la función de detección de secciones"""
    
    # Mapeo de palabras clave a secciones (mismo que en rag_service.py)
    section_keywords = {
        'syllabus': [
            'syllabus', 'programa', 'plan de estudios', 'temario', 
            'objetivos del curso', 'plan de curso', 'estructura del curso'
        ],
        'apuntes': [
            'apuntes', 'notas', 'clases', 'teoria', 'conceptos', 
            'notas de clase', 'resumen', 'resúmenes'
        ],
        'contenido': [
            'contenido', 'material', 'recursos', 'lecturas', 
            'materiales de estudio', 'recursos educativos', 'documentos'
        ],
        'guias': [
            'guias', 'guía', 'tutorial', 'tutoriales', 'manual', 
            'manuales', 'instructivo', 'instrucciones', 'ejercicios'
        ],
        'pruebas': [
            'pruebas', 'examenes', 'examen', 'evaluacion', 'evaluación',
            'test', 'quiz', 'parcial', 'final', 'tarea', 'tareas',
            'proyecto', 'proyectos', 'calificacion', 'calificación'
        ]
    }
    
    def detect_section_from_query(query):
        query_lower = query.lower()
        for section, keywords in section_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                return section
        return None
    
    # Casos de prueba
    test_cases = [
        "¿Qué información tienes sobre apuntes?",
        "Muéstrame el contenido del curso",
        "¿Cuáles son las guías disponibles?",
        "¿Hay pruebas o exámenes?",
        "¿Puedes mostrarme el syllabus?",
        "¿Qué notas de clase tenemos?",
        "¿Hay materiales de estudio?",
        "¿Cuándo es el examen final?",
        "¿Dónde están los tutoriales?",
        "¿Qué información general tienes?"
    ]
    
    print("=== PRUEBAS DE DETECCIÓN DE SECCIONES ===\n")
    
    for query in test_cases:
        detected = detect_section_from_query(query)
        result = detected if detected else "ninguna sección detectada"
        print(f"Consulta: '{query}'")
        print(f"Sección detectada: {result}")
        print("-" * 50)

if __name__ == "__main__":
    test_section_detection()
