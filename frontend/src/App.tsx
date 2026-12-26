import { useState } from 'react'
import { analyzeBoard, type StyleSpec } from './api'
import StylePanel from './StylePanel'
import './App.css'

const MAX_IMAGES = 20
const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp']

// "preview" is a temporary local address the browser makes for a thumbnail.
type BoardImage = { file: File; preview: string }

function App() {
  // State: when one of these changes, React redraws the page.
  const [images, setImages] = useState<BoardImage[]>([])
  const [style, setStyle] = useState<StyleSpec | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  function addFiles(files: FileList) {
    if (busy) return
    const usable = [...files].filter((f) => ALLOWED_TYPES.includes(f.type))
    const room = MAX_IMAGES - images.length
    const added = usable
      .slice(0, room)
      .map((file) => ({ file, preview: URL.createObjectURL(file) }))

    setImages([...images, ...added])
    setStyle(null) // the board changed, so the old style is out of date
    setError(
      added.length < files.length
        ? `Only JPEG, PNG or WebP images are added, up to ${MAX_IMAGES}.`
        : '',
    )
  }

  function removeImage(image: BoardImage) {
    URL.revokeObjectURL(image.preview) // free the memory
    setImages(images.filter((other) => other !== image))
    setStyle(null)
  }

  async function analyze() {
    setBusy(true)
    setError('')
    try {
      setStyle(await analyzeBoard(images.map((image) => image.file)))
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : String(problem))
    } finally {
      setBusy(false)
    }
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
      <h1>Design Agent</h1>
      <p>Turn your reference images into a screen.</p>

      <label className="dropzone">
        Drop images here, or click to choose
        <input
          type="file"
          accept={ALLOWED_TYPES.join(',')}
          multiple
          disabled={busy}
          onChange={(event) => {
            if (event.target.files) addFiles(event.target.files)
            event.target.value = '' // lets you pick the same file again
          }}
        />
      </label>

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

      <button onClick={analyze} disabled={busy || images.length === 0}>
        {busy ? 'Analyzing your board…' : 'Analyze board'}
      </button>

      {error && <p className="error">{error}</p>}
      {style && <StylePanel style={style} />}
    </main>
  )
}

export default App
