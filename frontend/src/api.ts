// Everything that talks to the backend.

export type StyleSpec = {
  palette: { hex: string; weight: number }[]
  mood_words: string[]
  typography: string
  density: string
  notes: string
}

const sleep = (ms: number) => new Promise((done) => setTimeout(done, ms))

// The free host puts the server to sleep when idle. This waits until it
// answers, and calls onSlow if that takes more than 3 seconds.
export async function wakeServer(onSlow: () => void) {
  const timer = setTimeout(onSlow, 3000)
  const giveUp = Date.now() + 2 * 60 * 1000
  try {
    while (Date.now() < giveUp) {
      // While waking, the host may answer with its own page instead of ours.
      const answer = await fetch('/api/health')
        .then((response) => response.json())
        .catch(() => null)
      if (answer?.status === 'ok') return
      await sleep(3000)
    }
    throw new Error('Could not reach the server.')
  } finally {
    clearTimeout(timer)
  }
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
