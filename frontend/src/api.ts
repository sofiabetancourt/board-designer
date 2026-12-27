// Everything that talks to the backend.

export type StyleSpec = {
  palette: { hex: string; weight: number }[]
  mood_words: string[]
  typography: string
  density: string
  notes: string
}

async function post(url: string, body?: FormData | string) {
  const response = await fetch(url, {
    method: 'POST',
    body,
    headers:
      typeof body === 'string' ? { 'Content-Type': 'application/json' } : {},
  })
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    // The backend puts its error message in "detail".
    const detail = data?.detail
    throw new Error(
      typeof detail === 'string' ? detail : 'Could not reach the server.',
    )
  }
  return data
}

export async function analyzeBoard(files: File[]) {
  const form = new FormData()
  for (const file of files) form.append('files', file)

  const { session_id } = await post('/api/sessions', form)
  const style: StyleSpec = await post(`/api/sessions/${session_id}/analyze`)
  return { sessionId: session_id as string, style }
}

export async function generateScreen(sessionId: string, prompt: string) {
  const body = JSON.stringify({ prompt })
  const result = await post(`/api/sessions/${sessionId}/generate`, body)
  return result as { version: number; html: string }
}

export async function iterateScreen(
  sessionId: string,
  feedback: string,
  version: number,
) {
  const body = JSON.stringify({ feedback, version })
  const result = await post(`/api/sessions/${sessionId}/iterate`, body)
  return result as { version: number; html: string }
}
