import type { StyleSpec } from './api'
import Module from './Module'

function StylePanel({ style }: { style: StyleSpec }) {
  return (
    <Module number="03" title="Your style" tone="cobalt" className="style-module">
      {/* How much of the board each colour had. */}
      <div className="ratio-bar" aria-hidden="true">
        {style.palette.map((colour, index) => (
          <div
            key={index}
            style={{ flexGrow: colour.weight, background: colour.hex }}
          />
        ))}
      </div>

      <ul className="swatches">
        {style.palette.map((colour, index) => (
          <li key={index}>
            <div className="swatch" style={{ background: colour.hex }}>
              <span>{Math.round(colour.weight * 100)}%</span>
            </div>
            <code>{colour.hex}</code>
          </li>
        ))}
      </ul>

      <ul className="moods">
        {style.mood_words.map((word) => (
          <li key={word} className="pill">
            {word}
          </li>
        ))}
      </ul>

      <div className="notes">
        <div>
          <h3>Typography</h3>
          <p>{style.typography}</p>
        </div>
        <div>
          <h3>Spacing and density</h3>
          <p>{style.density}</p>
        </div>
        <div className="notes-wide">
          <h3>Details</h3>
          <p>{style.notes}</p>
        </div>
      </div>
    </Module>
  )
}

export default StylePanel
