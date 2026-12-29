import { useState } from 'react'
import {
  analyzeBoard,
  generateScreen,
  iterateScreen,
  wakeServer,
  type StyleSpec,
} from './api'
import ChatPanel, { type Version } from './ChatPanel'
import Module from './Module'
import Orb from './Orb'
import Preview from './Preview'
import StylePanel from './StylePanel'
import './App.css'

const MAX_IMAGES = 20
const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp']

// "preview" is a temporary local address the browser makes for a thumbnail.
type BoardImage = { file: File; preview: string }

function App() {
  // State: when one of these changes, React redraws the page.
  const [images, setImages] = useState<BoardImage[]>([])
  const [board, setBoard] = useState<{
    sessionId: string
    style: StyleSpec
  } | null>(null)
  const [prompt, setPrompt] = useState('')
  const [versions, setVersions] = useState<Version[]>([])
  const [current, setCurrent] = useState(0) // number of the version shown
  const html = versions.find((v) => v.number === current)?.html ?? ''
  // The loading message. Empty means nothing is running.
  const [step, setStep] = useState('')
  const busy = step !== ''
  const [error, setError] = useState('')

  function addFiles(files: FileList) {
    if (busy) return
    const usable = [...files].filter((f) => ALLOWED_TYPES.includes(f.type))
    const room = MAX_IMAGES - images.length
    const added = usable
      .slice(0, room)
      .map((file) => ({ file, preview: URL.createObjectURL(file) }))

    setImages([...images, ...added])
    clearResults() // the board changed, so the old results are out of date
    setError(
      added.length < files.length
        ? `Only JPEG, PNG or WebP images are added, up to ${MAX_IMAGES}.`
        : '',
    )
  }

  function removeImage(image: BoardImage) {
    URL.revokeObjectURL(image.preview) // free the memory
    setImages(images.filter((other) => other !== image))
    clearResults()
  }

  function clearResults() {
    setBoard(null)
    setVersions([])
  }

  // Runs a slow request, showing errors. Returns true if it worked.
  async function run(work: () => Promise<void>) {
    setError('')
    try {
      setStep('Connecting…')
      await wakeServer(() => setStep('Waking up the server…'))
      await work()
      return true
    } catch (problem) {
      const message = problem instanceof Error ? problem.message : String(problem)
      // The server restarted and forgot us, so analyze again next time.
      if (message.startsWith('Session not found')) {
        setBoard(null)
        setError('The server restarted. Press Generate to start again.')
      } else {
        setError(message)
      }
      return false
    } finally {
      setStep('')
    }
  }

  function addVersion(version: Version) {
    setVersions((list) => [...list, version])
    setCurrent(version.number)
  }

  function generate() {
    return run(async () => {
      // Only analyze if we haven't already done it for these images.
      let analyzed = board
      if (!analyzed) {
        setStep('Analyzing your board…')
        analyzed = await analyzeBoard(images.map((image) => image.file))
        setBoard(analyzed)
        setVersions([]) // a new session starts counting from 1 again
      }
      setStep('Designing…')
      const result = await generateScreen(analyzed.sessionId, prompt)
      addVersion({ number: result.version, html: result.html, prompt })
    })
  }

  async function iterate(feedback: string) {
    if (!board) {
      setError('Press Generate to start again.')
      return false
    }
    return run(async () => {
      setStep('Applying your feedback…')
      const result = await iterateScreen(board.sessionId, feedback, current)
      addVersion({ number: result.version, html: result.html, prompt: feedback })
    })
  }

  function download() {
    // Wrap the text in a temporary file, then click a link to it.
    const url = URL.createObjectURL(new Blob([html], { type: 'text/html' }))
    const link = document.createElement('a')
    link.href = url
    link.download = 'screen.html'
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    // Dropping anywhere on the page counts. preventDefault stops the
    // browser from just opening the dropped file.
    <main
      onDragOver={(event) => event.preventDefault()}
      onDrop={(event) => {
        event.preventDefault()
        addFiles(event.dataTransfer.files)
      }}
    >
      <div className="frame">
        <header className="hero">
          <div>
            <h1>
              <span>Design</span> <span className="outline">Agent</span>
            </h1>
            <p>Turn your reference images into a screen.</p>
          </div>
          <Orb />
        </header>

        <Module
          number="01"
          title="Mood board"
          tone="chrome"
          tag={`${images.length} / ${MAX_IMAGES} images`}
          className="upload-module"
        >
          <div className="dropzone">
            <label>
              <span>Drop images here, or click to choose</span>
              <input
                className="sr-only"
                type="file"
                accept={ALLOWED_TYPES.join(',')}
                multiple
                disabled={busy}
                onChange={(event) => {
                  if (event.target.files) addFiles(event.target.files)
                  event.target.value = '' // lets you pick the same file again
                }}
              />
              <span className="btn btn--ink">Choose files</span>
            </label>

            {/* Outside the label, so clicking a picture doesn't open the picker. */}
            {images.length > 0 && (
              <ul className="thumbnails">
                {images.map((image) => (
                  <li key={image.preview}>
                    <img src={image.preview} alt={image.file.name} />
                    <button
                      onClick={() => removeImage(image)}
                      disabled={busy}
                      aria-label={`Remove ${image.file.name}`}
                    >
                      ×
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </Module>

        <Module number="02" title="Screen prompt" tone="dark" className="prompt-module">
          <div className="module-body">
            <textarea
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              placeholder="What should the screen be? e.g. habit-tracker dashboard"
              aria-label="What should the screen be?"
              maxLength={1000}
              rows={3}
            />
            <button
              className="btn btn--cyan"
              onClick={generate}
              disabled={busy || images.length === 0 || !prompt.trim()}
            >
              ✦ Generate
            </button>

            {step && (
              <p className="step" role="status">
                {step}
              </p>
            )}
            {error && <p className="error">{error}</p>}
          </div>
        </Module>

        {board && <StylePanel style={board.style} />}
        {html && (
          <>
            <Module
              number="04"
              title="Preview"
              tone="cobalt"
              tag={`v${current}`}
              className="preview-module"
            >
              <div className="module-body">
                <button className="btn btn--cream" onClick={download}>
                  Download HTML
                </button>
                <Preview html={html} />
              </div>
            </Module>
            <ChatPanel
              versions={versions}
              current={current}
              busy={busy}
              onSelect={setCurrent}
              onSend={iterate}
            />
          </>
        )}
      </div>
    </main>
  )
}

export default App
