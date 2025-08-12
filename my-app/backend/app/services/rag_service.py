# app/services/rag_service.py
import asyncio
import uuid
import re
import unicodedata
from typing import List, Dict, Any, Optional
from datetime import datetime

import chromadb
from chromadb.config import Settings as ChromaSettings
import openai

from ..core.config import settings
from ..models.schemas import SearchResult
from .document_processor import DocumentProcessor

class SimpleTextSplitter:
    """Divisor de texto simple sin LangChain"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text: str) -> List[str]:
        """Divide texto en chunks"""
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Si no es el último chunk, buscar un punto de corte natural
            if end < len(text):
                # Buscar el último espacio en los últimos 100 caracteres
                last_space = text.rfind(' ', end - 100, end)
                if last_space > start:
                    end = last_space
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - self.chunk_overlap
            if start >= len(text):
                break
        
        return chunks

class RAGService:
    """Servicio de Retrieval Augmented Generation"""
    
    def __init__(self):
        self.client = None
        self.openai_client = None
        self.text_splitter = None
        self.collections = {}  # course_id -> collection
        self.document_processor = DocumentProcessor()
        
    async def initialize(self):
        """Inicializar el servicio RAG"""
        try:
            # Configurar OpenAI
            self.openai_client = openai.OpenAI(api_key=settings.openai_api_key)
            
            # Configurar ChromaDB
            self.client = chromadb.PersistentClient(path="./chroma_db")
            
            # Configurar text splitter
            self.text_splitter = SimpleTextSplitter(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap,
            )
            
            print("✅ RAG Service inicializado correctamente")
            
        except Exception as e:
            print(f"❌ Error inicializando RAG Service: {e}")
            raise e
    
    def normalize_collection_name(self, course_id: str) -> str:
        """Normaliza el nombre del curso para que sea válido en ChromaDB"""
        # Convertir caracteres especiales a ASCII
        normalized = unicodedata.normalize('NFD', course_id)
        # Remover caracteres diacríticos
        ascii_text = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
        
        # Reemplazar caracteres no válidos con guiones bajos
        # ChromaDB acepta: [a-zA-Z0-9._-]
        clean_name = re.sub(r'[^a-zA-Z0-9._-]', '_', ascii_text)
        
        # Asegurar que empiece y termine con un carácter válido
        clean_name = re.sub(r'^[^a-zA-Z0-9]+', '', clean_name)
        clean_name = re.sub(r'[^a-zA-Z0-9]+$', '', clean_name)
        
        # Asegurar que tenga al menos 3 caracteres
        if len(clean_name) < 3:
            clean_name = f"course_{clean_name}_default"
        
        return clean_name
    
    async def get_or_create_collection(self, course_id: str):
        """Obtiene o crea una colección para un curso"""
        normalized_course_id = self.normalize_collection_name(course_id)
        collection_name = f"course_{normalized_course_id}"
        
        if course_id in self.collections:
            return self.collections[course_id]
        
        try:
            # Intentar obtener la colección existente
            collection = self.client.get_collection(name=collection_name)
        except Exception:
            # Si no existe, crearla
            collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": f"Documentos del curso {course_id}"}
            )
        
        self.collections[course_id] = collection
        return collection
    
    def _detect_section_from_query(self, query: str) -> List[str]:
        """Detecta las secciones específicas mencionadas en la consulta"""
        query_lower = query.lower()
        
        # Mapeo de palabras clave a secciones (alineado con frontend)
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
                'proyecto', 'proyectos', 'calificacion', 'calificación',
                'años anteriores', 'evaluaciones pasadas', 'examenes previos'
            ]
        }
        
        detected_sections = []
        for section, keywords in section_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                detected_sections.append(section)
        
        return detected_sections if detected_sections else []
    
    async def add_document(self, course_id: str, file_path: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Agregar un documento al índice RAG"""
        try:
            print(f"📄 Procesando documento: {metadata.get('original_name', 'Unknown')}")
            
            # Procesar el documento
            content = await self.document_processor.process_document(
                file_path, metadata.get('mimetype', '')
            )
            
            if not content:
                raise ValueError("No se pudo extraer contenido del documento")
            
            # Dividir en chunks
            chunks = self.text_splitter.split_text(content)
            print(f"📝 Documento dividido en {len(chunks)} chunks")
            
            if not chunks:
                raise ValueError("No se generaron chunks del documento")
            
            # Generar embeddings
            embeddings = await self._generate_embeddings(chunks)
            
            # Obtener colección
            collection = await self.get_or_create_collection(course_id)
            
            # Preparar datos para ChromaDB
            ids = [str(uuid.uuid4()) for _ in chunks]
            metadatas = []
            
            for i, chunk in enumerate(chunks):
                # Asegurar que todos los valores de metadata sean tipos compatibles con ChromaDB
                clean_metadata = {}
                for key, value in metadata.items():
                    if isinstance(value, datetime):
                        clean_metadata[key] = value.isoformat()
                    elif isinstance(value, (str, int, float, bool)) or value is None:
                        clean_metadata[key] = value
                    else:
                        clean_metadata[key] = str(value)
                
                chunk_metadata = {
                    **clean_metadata,
                    "course_id": course_id,
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "chunk_id": ids[i]
                }
                metadatas.append(chunk_metadata)
            
            # Agregar a ChromaDB
            collection.add(
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas,
                ids=ids
            )
            
            print(f"✅ Documento {metadata.get('original_name')} indexado correctamente")
            
            return {
                "success": True,
                "chunks_count": len(chunks),
                "document_id": metadata.get('id'),
                "chunk_ids": ids
            }
            
        except Exception as e:
            print(f"❌ Error agregando documento: {e}")
            raise e
    
    async def search_relevant_content(self, course_id: str, query: str, limit: int = 5, section: str = None) -> List[SearchResult]:
        """Buscar contenido relevante para una consulta, opcionalmente filtrado por sección"""
        try:
            collection = await self.get_or_create_collection(course_id)
            
            # Crear embedding para la consulta
            query_embedding = self.openai_client.embeddings.create(
                input=query,
                model="text-embedding-ada-002"
            ).data[0].embedding
            
            # Preparar filtros por sección si se especifica
            where_filter = None
            if section:
                where_filter = {"section": section}
            
            # Buscar documentos similares
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                where=where_filter  # ← Filtrar por sección
            )
            
            search_results = []
            if results['documents'] and results['documents'][0]:
                for i, (doc, metadata, score) in enumerate(zip(
                    results['documents'][0],
                    results['metadatas'][0], 
                    results['distances'][0]
                )):
                    search_results.append(SearchResult(
                        content=doc,
                        document=metadata.get('original_name', metadata.get('filename', 'unknown')),
                        section=metadata.get('section', 'N/A'),
                        similarity=1 - score  # ChromaDB usa distancia, convertir a similitud
                    ))
            
            return search_results
            
        except Exception as e:
            print(f"❌ Error buscando contenido: {e}")
            return []
    
    async def search_all_collections(self, query: str, limit: int = 5, section: str = None) -> List[SearchResult]:
        """Buscar contenido relevante en todas las colecciones disponibles"""
        try:
            # Crear embedding para la consulta
            query_embedding = self.openai_client.embeddings.create(
                input=query,
                model="text-embedding-ada-002"
            ).data[0].embedding
            
            all_results = []
            collections = self.client.list_collections()
            
            print(f"🔍 Buscando en {len(collections)} colecciones disponibles...")
            
            for collection_info in collections:
                try:
                    collection = self.client.get_collection(collection_info.name)
                    
                    # Preparar filtros por sección si se especifica
                    where_filter = None
                    if section:
                        where_filter = {"section": section}
                    
                    # Buscar documentos similares
                    results = collection.query(
                        query_embeddings=[query_embedding],
                        n_results=limit,
                        where=where_filter
                    )
                    
                    if results['documents'] and results['documents'][0]:
                        for i, (doc, metadata, score) in enumerate(zip(
                            results['documents'][0],
                            results['metadatas'][0], 
                            results['distances'][0]
                        )):
                            all_results.append(SearchResult(
                                content=doc,
                                document=f"{metadata.get('original_name', 'unknown')} - {collection_info.name}",
                                section=metadata.get('section', 'N/A'),
                                similarity=1 - score
                            ))
                            
                except Exception as e:
                    print(f"⚠️ Error buscando en colección {collection_info.name}: {e}")
                    continue
            
            # Ordenar por similarity y devolver los mejores resultados
            all_results.sort(key=lambda x: x.similarity, reverse=True)
            return all_results[:limit]
            
        except Exception as e:
            print(f"❌ Error buscando en todas las colecciones: {e}")
            return []
    
    async def search_multiple_sections(self, course_id: str, query: str, sections: List[str], limit_per_section: int = 3) -> List[SearchResult]:
        """Buscar contenido relevante en múltiples secciones específicas"""
        try:
            all_results = []
            
            for section in sections:
                print(f"🔍 Buscando en sección: {section}")
                # Buscar en la colección específica del curso
                section_results = await self.search_relevant_content(course_id, query, limit_per_section, section)
                
                # Si no encuentra nada en el curso específico, buscar en todas las colecciones
                if not section_results:
                    print(f"🔍 No se encontró contenido en {course_id}/{section}, buscando en todas las colecciones...")
                    section_results = await self.search_all_collections(query, limit_per_section, section)
                
                # Agregar identificador de sección a los resultados
                for result in section_results:
                    # Asegurar que el resultado tenga la sección correcta
                    if result.section == 'N/A':
                        result.section = section
                
                all_results.extend(section_results)
            
            # Ordenar por relevancia y eliminar duplicados
            all_results.sort(key=lambda x: x.similarity, reverse=True)
            
            # Eliminar resultados duplicados basados en contenido
            seen_content = set()
            unique_results = []
            for result in all_results:
                content_hash = hash(result.content[:100])  # Hash de los primeros 100 caracteres
                if content_hash not in seen_content:
                    seen_content.add(content_hash)
                    unique_results.append(result)
            
            return unique_results[:limit_per_section * len(sections)]
            
        except Exception as e:
            print(f"❌ Error buscando en múltiples secciones: {e}")
            return []
    
    async def search_by_section(self, course_id: str, section: str, query: str = "", limit: int = 10) -> List[SearchResult]:
        """Buscar todo el contenido de una sección específica"""
        try:
            collection = await self.get_or_create_collection(course_id)
            
            if query:
                # Búsqueda semántica dentro de la sección
                return await self.search_relevant_content(course_id, query, limit, section)
            else:
                # Obtener todo el contenido de la sección
                results = collection.get(
                    where={"section": section},
                    limit=limit
                )
                
                search_results = []
                if results['documents']:
                    for doc, metadata in zip(results['documents'], results['metadatas']):
                        search_results.append(SearchResult(
                            content=doc,
                            document=metadata.get('original_name', metadata.get('filename', 'unknown')),
                            section=section,
                            similarity=1.0  # Score máximo para contenido exacto de sección
                        ))
                
                return search_results
                
        except Exception as e:
            print(f"❌ Error buscando por sección: {e}")
            return []
            
            # Generar embedding de la consulta
            query_embedding = await self._generate_embeddings([query])
            
            # Realizar búsqueda
            results = collection.query(
                query_embeddings=query_embedding,
                n_results=limit,
                include=['documents', 'metadatas', 'distances']
            )
            
            search_results = []
            
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i]
                    distance = results['distances'][0][i]
                    similarity = 1 - distance  # Convertir distancia a similaridad
                    
                    if similarity >= settings.similarity_threshold:
                        search_results.append(SearchResult(
                            content=doc,
                            document=metadata.get('original_name', 'Unknown'),
                            section=metadata.get('section', 'Unknown'),
                            similarity=similarity
                        ))
            
            return search_results
            
        except Exception as e:
            print(f"❌ Error buscando contenido: {e}")
            return []
    
    async def generate_response(self, course_id: str, user_message: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """Generar respuesta usando RAG y OpenAI con detección inteligente de secciones"""
        try:
            if conversation_history is None:
                conversation_history = []
            
            # Verificar si la API key está configurada
            if not self.openai_client or not settings.openai_api_key or settings.openai_api_key == "sk-tu-api-key-real-aqui":
                print("⚠️ ADVERTENCIA: API key de OpenAI no configurada correctamente")
                return await self._generate_mock_response(course_id, user_message)
            
            # Detectar secciones específicas en la pregunta
            detected_sections = self._detect_section_from_query(user_message)
            
            # Buscar contenido relevante
            if detected_sections:
                if len(detected_sections) == 1:
                    # Una sola sección detectada
                    section = detected_sections[0]
                    print(f"🎯 Detectada consulta específica de sección: {section}")
                    relevant_content = await self.search_relevant_content(course_id, user_message, limit=5, section=section)
                    # Si no encuentra nada en esa sección, buscar en todo el curso específico
                    if not relevant_content:
                        relevant_content = await self.search_relevant_content(course_id, user_message, limit=5)
                    # Si aún no encuentra nada, buscar en todas las colecciones
                    if not relevant_content:
                        print(f"🔍 No se encontró contenido en el curso {course_id}, buscando en todas las colecciones...")
                        relevant_content = await self.search_all_collections(user_message, limit=5, section=section)
                else:
                    # Múltiples secciones detectadas
                    print(f"🎯 Detectadas múltiples secciones: {', '.join(detected_sections)}")
                    relevant_content = await self.search_multiple_sections(course_id, user_message, detected_sections, limit_per_section=2)
                    
                    # Si no encuentra suficiente contenido, hacer búsqueda general como respaldo
                    if len(relevant_content) < 3:
                        print(f"🔍 Contenido insuficiente en secciones específicas, ampliando búsqueda...")
                        general_results = await self.search_relevant_content(course_id, user_message, limit=3)
                        if not general_results:
                            general_results = await self.search_all_collections(user_message, limit=3)
                        
                        # Combinar resultados evitando duplicados
                        existing_content = {result.content[:100] for result in relevant_content}
                        for result in general_results:
                            if result.content[:100] not in existing_content:
                                relevant_content.append(result)
            else:
                # Búsqueda general en todo el curso
                relevant_content = await self.search_relevant_content(course_id, user_message, limit=5)
                # Si no encuentra nada, buscar en todas las colecciones
                if not relevant_content:
                    print(f"🔍 No se encontró contenido en el curso {course_id}, buscando en todas las colecciones...")
                    relevant_content = await self.search_all_collections(user_message, limit=5)
            
            # Construir contexto con información de secciones
            context_parts = []
            sources = []
            
            for item in relevant_content[:3]:  # Usar top 3 resultados
                section_info = f" (📁 Sección: {item.section})" if item.section != 'N/A' else ""
                context_parts.append(
                    f"📄 Documento: {item.document}{section_info}\n"
                    f"📝 Contenido: {item.content}\n"
                    f"📊 Relevancia: {round(item.similarity * 100)}%"
                )
                sources.append(f"{item.document} - Sección: {item.section}")
            
            context = "\n\n" + "="*50 + "\n\n".join(context_parts) if context_parts else "No se encontró contenido relevante en los documentos del curso."
            
            # Construir prompt del sistema mejorado
            # Crear contexto de secciones detectadas
            if detected_sections:
                if len(detected_sections) == 1:
                    section_context = f"\n\n🎯 SECCIÓN DETECTADA: {detected_sections[0].upper()}"
                else:
                    sections_str = ", ".join([section.upper() for section in detected_sections])
                    section_context = f"\n\n🎯 SECCIONES DETECTADAS: {sections_str}"
            else:
                section_context = ""
            
            system_prompt = f"""Eres un asistente académico especializado en ayudar con el curso.

INSTRUCCIONES:
- Usa ÚNICAMENTE la información de los documentos proporcionados
- Si la pregunta es sobre una sección específica (syllabus, contenido, apuntes), enfócate en esa información
- Menciona de qué sección viene cada información que uses
- Si no tienes información suficiente, indícalo claramente{section_context}

CONTEXTO DE LOS DOCUMENTOS:
{context}

IMPORTANTE: Responde en español de manera clara y académica."""

            # Preparar mensajes para la conversación
            messages = [{"role": "system", "content": system_prompt}]
            
            # Agregar historial de conversación (últimos 6 mensajes)
            for msg in conversation_history[-6:]:
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
            
            # Agregar mensaje actual
            messages.append({"role": "user", "content": user_message})
            
            # Generar respuesta con OpenAI
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
            )
            
            assistant_response = response.choices[0].message.content
            
            return {
                "response": assistant_response,
                "sources": sources,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Error generando respuesta: {e}")
            # En caso de error, devolver respuesta basada en el contexto encontrado
            return await self._generate_mock_response(course_id, user_message)
    
    async def _generate_mock_response(self, course_id: str, user_message: str) -> Dict[str, Any]:
        """Generar respuesta mock cuando no hay API key de OpenAI configurada"""
        try:
            # Detectar sección y buscar contenido
            detected_section = self._detect_section_from_query(user_message)
            
            if detected_section:
                relevant_content = await self.search_relevant_content(course_id, user_message, limit=3, section=detected_section)
                # Si no encuentra nada en la colección específica, buscar en todas
                if not relevant_content:
                    relevant_content = await self.search_all_collections(user_message, limit=3, section=detected_section)
            else:
                relevant_content = await self.search_relevant_content(course_id, user_message, limit=3)
                # Si no encuentra nada en la colección específica, buscar en todas
                if not relevant_content:
                    relevant_content = await self.search_all_collections(user_message, limit=3)
            
            if relevant_content:
                # Construir respuesta basada en el contenido encontrado
                sources = [f"{item.document} - Sección: {item.section}" for item in relevant_content]
                
                content_summary = []
                for item in relevant_content:
                    section_info = f" (Sección: {item.section})" if item.section != 'N/A' else ""
                    content_summary.append(f"• {item.content[:200]}...{section_info}")
                
                section_text = f" específicamente en la sección '{detected_section}'" if detected_section else ""
                
                response = f"""Basándome en los documentos del curso{section_text}, he encontrado la siguiente información:

{chr(10).join(content_summary)}

📋 **Fuentes consultadas:**
{chr(10).join(f"- {source}" for source in sources)}

💡 Esta respuesta está basada en el contenido de los documentos que has subido al sistema."""
                
            else:
                response = f"""No he encontrado información específica sobre "{user_message}" en los documentos del curso que tienes almacenados.

🔍 **Sugerencias:**
1. Verifica que hayas subido documentos relacionados con tu consulta
2. Intenta reformular tu pregunta con términos más específicos
3. Asegúrate de que los documentos contengan la información que buscas

💡 El sistema buscó{f" en la sección '{detected_section}'" if detected_section else ""} pero no encontró coincidencias relevantes."""
            
            return {
                "response": response,
                "sources": [f"{item.document} - Sección: {item.section}" for item in relevant_content] if relevant_content else [],
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Error en respuesta mock: {e}")
            return {
                "response": "Lo siento, ha ocurrido un error al procesar tu consulta. Por favor, verifica que hayas subido documentos al sistema e intenta nuevamente.",
                "sources": [],
                "timestamp": datetime.now().isoformat()
            }
    
    async def delete_document(self, course_id: str, document_id: str):
        """Eliminar un documento del índice"""
        try:
            collection = await self.get_or_create_collection(course_id)
            
            # Buscar todos los chunks del documento
            results = collection.get(
                where={"id": document_id},
                include=['ids']
            )
            
            if results['ids']:
                collection.delete(ids=results['ids'])
                print(f"🗑️ Eliminados {len(results['ids'])} chunks del documento {document_id}")
            
        except Exception as e:
            print(f"❌ Error eliminando documento: {e}")
    
    async def delete_course(self, course_id: str):
        """Eliminar toda la colección de un curso"""
        try:
            collection_name = f"course_{course_id}"
            self.client.delete_collection(name=collection_name)
            
            if course_id in self.collections:
                del self.collections[course_id]
                
            print(f"🗑️ Curso {course_id} eliminado del índice RAG")
            
        except Exception as e:
            print(f"❌ Error eliminando curso: {e}")
    
    async def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generar embeddings para una lista de textos"""
        try:
            embeddings = []
            for text in texts:
                response = self.openai_client.embeddings.create(
                    model="text-embedding-ada-002",
                    input=text
                )
                embeddings.append(response.data[0].embedding)
            
            return embeddings
            
        except Exception as e:
            print(f"❌ Error generando embeddings: {e}")
            raise e
