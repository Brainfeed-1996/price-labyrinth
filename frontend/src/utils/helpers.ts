export const generateId = (): string => {
  return Math.random().toString(16).slice(2, 10)
}

export const truncate = (str: string, len: number): string => {
  if (str.length <= len) return str
  return str.slice(0, len) + '...'
}

export const copyToClipboard = async (text: string): Promise<boolean> => {
  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch {
    return false
  }
}