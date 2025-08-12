// frontend/src/lib/api.ts
export const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export type Item = { id: number; name: string };

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
};

export type ChatRequest = {
  course_id: string;
  message: string;
  conversation_history: ChatMessage[];
};

export type ChatResponse = {
  response: string;
  sources: string[];
  timestamp: string;
};

export type SearchRequest = {
  course_id: string;
  query: string;
  limit?: number;
};

export type SearchResult = {
  content: string;
  source: string;
  score: number;
};

export async function listItems(): Promise<Item[]> {
  const r = await fetch(`${API_URL}/api/items`);
  if (!r.ok) throw new Error("Error listando items");
  return r.json();
}

export async function addItem(name: string): Promise<Item> {
  const r = await fetch(`${API_URL}/api/items`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  if (!r.ok) throw new Error("Error creando item");
  return r.json();
}

export async function sendChatMessage(request: ChatRequest): Promise<ChatResponse> {
  const r = await fetch(`${API_URL}/api/chat/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  if (!r.ok) {
    const error = await r.text();
    throw new Error(`Error enviando mensaje: ${error}`);
  }
  return r.json();
}

export async function searchCourseContent(courseId: string, query: string): Promise<SearchResult[]> {
  const request: SearchRequest = {
    course_id: courseId,
    query: query,
    limit: 5
  };
  
  const r = await fetch(`${API_URL}/api/chat/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  if (!r.ok) {
    const error = await r.text();
    throw new Error(`Error buscando en el contenido del curso: ${error}`);
  }
  return r.json();
}

export async function checkBackendHealth(): Promise<any> {
  const r = await fetch(`${API_URL}/health`);
  if (!r.ok) throw new Error("Backend no disponible");
  return r.json();
}

export async function uploadFile(file: File, courseId: string, section: string): Promise<any> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('course_id', courseId);
  formData.append('section', section);

  const r = await fetch(`${API_URL}/api/files/upload`, {
    method: "POST",
    body: formData,
  });
  
  if (!r.ok) {
    const error = await r.text();
    throw new Error(`Error subiendo archivo: ${error}`);
  }
  
  return r.json();
}
