import type { StyleSpec } from './api'

function StylePanel({ style }: { style: StyleSpec }) {
  return (
    <section>
      <h2>Your style</h2>

      <ul className="swatches">
        {style.palette.map((colour, index) => (
          <li key={index}>
            <div className="swatch" style={{ background: colour.hex }} />
            <code>{colour.hex}</code>
          </li>
        ))}
      </ul>

      <ul className="moods">
        {style.mood_words.map((word) => (
          <li key={word}>{word}</li>
        ))}
      </ul>

      <h3>Typography</h3>
      <p>{style.typography}</p>
      <h3>Spacing and density</h3>
      <p>{style.density}</p>
      <h3>Details</h3>
      <p>{style.notes}</p>
    </section>
  )
}

export default StylePanel
