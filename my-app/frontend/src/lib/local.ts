const getKey = (type: string) => `mock-${type}-v1`;

export function loadAll(type: string) {
  try {
    const raw = localStorage.getItem(getKey(type));
    return raw ? JSON.parse(raw) as any[] : [];
  } catch {
    return [];
  }
}

export function saveAll(type: string, items: any[]) {
  localStorage.setItem(getKey(type), JSON.stringify(items));
}
