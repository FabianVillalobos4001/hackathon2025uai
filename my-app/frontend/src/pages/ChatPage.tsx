import { useState, useEffect } from "react";
import { useApp } from "../store";
import { sendChatMessage, checkBackendHealth, type ChatMessage } from "../lib/api";

type Msg = { role: "user" | "assistant"; text: string; sources?: string[] };

export default function ChatPage() {
  const { selectedCourse, getSelectedCourse } = useApp();
  const selectedCourseData = getSelectedCourse();
  const [msgs, setMsgs] = useState<Msg[]>([
    { 
      role: "assistant", 
      text: "¡Hola! 👋 Soy tu asistente educativo inteligente. Puedo ayudarte con consultas sobre tu curso basándome en el contenido y syllabus que has subido, complementando con información adicional cuando sea necesario." 
    }
  ]);
  const [draft, setDraft] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [backendConnected, setBackendConnected] = useState(false);

  useEffect(() => {
    // Verificar conexión con el backend al cargar
    checkBackendHealth()
      .then(() => setBackendConnected(true))
      .catch(() => setBackendConnected(false));
  }, []);

  async function handleAcademicQuery() {
    if (!draft.trim() || !selectedCourse || !backendConnected) return;
    
    const userMessage = draft;
    
    setMsgs(prev => [...prev, { role: "user", text: userMessage }]);
    setIsLoading(true);
    setDraft("");

    try {
      // Preparar historial de conversación
      const conversationHistory: ChatMessage[] = msgs.map(msg => ({
        role: msg.role,
        content: msg.text,
        timestamp: new Date().toISOString()
      }));

      // Enviar consulta académica al asistente
      const response = await sendChatMessage({
        course_id: selectedCourse,
        message: userMessage,
        conversation_history: conversationHistory
      });

      setMsgs(prev => [...prev, { 
        role: "assistant", 
        text: response.response,
        sources: response.sources 
      }]);

    } catch (error) {
      console.error("Error:", error);
      setMsgs(prev => [...prev, { 
        role: "assistant", 
        text: "❌ Lo siento, hubo un error al procesar tu consulta. Asegúrate de que el backend esté funcionando y que hayas configurado tu API key de OpenAI." 
      }]);
    } finally {
      setIsLoading(false);
    }
  }

  if (!selectedCourse) {
    return (
      <div className="p-6 h-full flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-400 text-lg mb-2">🎓 Selecciona un curso</p>
          <p className="text-gray-500">Para usar el chat de agentes, primero selecciona un curso desde la biblioteca.</p>
        </div>
      </div>
    );
  }

  if (!backendConnected) {
    return (
      <div className="p-6 h-full flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-400 text-lg mb-2">⚠️ Backend no conectado</p>
          <p className="text-gray-500">No se puede conectar con el servidor. Verifica que Docker esté ejecutándose.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 h-full flex flex-col">
      {/* Header con información del curso */}
      <div className="mb-4 p-3 bg-blue-600/20 rounded-lg border border-blue-600/30">
        <p className="text-blue-300 text-sm">📚 Curso activo: <span className="font-medium">{selectedCourseData?.name || 'Curso sin nombre'}</span></p>
        <p className="text-blue-200/70 text-xs mt-1">Analizaré el contenido de este curso para ayudarte con tus consultas académicas</p>
      </div>

      {/* Mensajes */}
      <div className="flex-1 overflow-y-auto space-y-3 mb-4">
        {msgs.map((m, i) => (
          <div key={i} className={`max-w-[80%] px-4 py-3 rounded-2xl ${
            m.role === "user" 
              ? "bg-blue-600 text-white ml-auto" 
              : "bg-white/10 text-white border border-white/20"
          }`}>
            <div className="whitespace-pre-wrap">{m.text}</div>
            {m.sources && m.sources.length > 0 && (
              <div className="mt-2 pt-2 border-t border-white/20">
                <p className="text-xs text-white/60 mb-1">📄 Fuentes consultadas:</p>
                {m.sources.map((source, idx) => (
                  <p key={idx} className="text-xs text-white/80">• {source}</p>
                ))}
              </div>
            )}
          </div>
        ))}
        
        {isLoading && (
          <div className="max-w-[80%] px-4 py-3 rounded-2xl bg-white/10 text-white border border-white/20">
            <div className="flex items-center space-x-2">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              <span>Procesando tu consulta académica...</span>
            </div>
          </div>
        )}
      </div>

      {/* Input area */}
      <div className="space-y-3">
        <div className="flex gap-2">
          <input
            className="flex-1 px-4 py-3 rounded-xl bg-white/10 text-white outline-none border border-white/20 focus:border-blue-400"
            placeholder="¿Qué consulta tienes sobre tu curso?"
            value={draft}
            onChange={e => setDraft(e.target.value)}
            onKeyDown={e => e.key === "Enter" && !isLoading && handleAcademicQuery()}
            disabled={isLoading}
          />
          <button 
            className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-medium disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
            onClick={handleAcademicQuery}
            disabled={isLoading || !draft.trim()}
          >
            <span>🤖</span>
            <span>Consultar</span>
          </button>
        </div>
        
        <div className="text-center">
          <p className="text-xs text-gray-400">
            💡 Este agente responde consultas académicas basándose en el contenido y syllabus subidos al curso
          </p>
        </div>
      </div>
    </div>
  );
}
