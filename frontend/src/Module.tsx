import type { ReactNode } from 'react'

type Props = {
  number: string
  title: string
  tone: 'chrome' | 'dark' | 'cobalt' // colour of the title bar
  tag?: string // small label on the right of the bar
  className?: string
  children: ReactNode
}

// One framed, numbered section of the page.
function Module({ number, title, tone, tag, className = '', children }: Props) {
  return (
    <section className={`module ${className}`}>
      <div className={`module-bar module-bar--${tone}`}>
        <div className="module-title">
          <span className="module-index">{number}</span>
          <h2>{title}</h2>
        </div>
        {tag && <span className="pill">{tag}</span>}
      </div>
      {children}
    </section>
  )
}

export default Module
