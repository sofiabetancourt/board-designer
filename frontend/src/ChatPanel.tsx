import { useState } from 'react'
import Module from './Module'

export type Version = { number: number; html: string; prompt: string }

type Props = {
  versions: Version[]
  current: number // the version on screen
  busy: boolean
  onSelect: (number: number) => void
  onSend: (feedback: string) => Promise<boolean> // true if it worked
}

function ChatPanel({ versions, current, busy, onSelect, onSend }: Props) {
  const [feedback, setFeedback] = useState('')

  async function send() {
    // Keep the text if it failed, so you don't have to type it again.
    if (await onSend(feedback)) setFeedback('')
  }

  return (
    <Module
      number="05"
      title="Versions & refine"
      tone="chrome"
      tag={`${versions.length} saved`}
    >
      <ol className="versions">
        {versions.map((version) => (
          <li key={version.number}>
            <button
              onClick={() => onSelect(version.number)}
              aria-pressed={version.number === current}
            >
              <strong>v{version.number}</strong>
              <span>{version.prompt}</span>
            </button>
          </li>
        ))}
      </ol>

      {/* A form, so pressing Enter sends too. */}
      <form
        className="chat"
        onSubmit={(event) => {
          event.preventDefault()
          send()
        }}
      >
        <input
          value={feedback}
          onChange={(event) => setFeedback(event.target.value)}
          placeholder={`Change v${current}, e.g. less pink, bolder header`}
          maxLength={1000}
        />
        <button className="btn btn--pink" disabled={busy || !feedback.trim()}>
          Send
        </button>
      </form>
    </Module>
  )
}

export default ChatPanel
