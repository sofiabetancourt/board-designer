// Everything that talks to the backend.

export type StyleSpec = {
  palette: { hex: string; weight: number }[]
  mood_words: string[]
  typography: string
  density: string
  notes: string
}

async function post(url: string, body?: FormData) {
  const response = await fetch(url, { method: 'POST', body })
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

export async function analyzeBoard(files: File[]): Promise<StyleSpec> {
  const form = new FormData()
  for (const file of files) form.append('files', file)

  const { session_id } = await post('/api/sessions', form)
  return post(`/api/sessions/${session_id}/analyze`)
}
