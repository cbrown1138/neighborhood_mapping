import { useState } from 'react'
import { RANKINGS } from '../config'

// Legend with show/hide toggles. Counts show "—" until data is loaded.
export default function Legend({ visible, onToggle, counts = {} }) {
  const [open, setOpen] = useState(true)

  return (
    <aside className={`panel legend ${open ? 'is-open' : ''}`}>
      <button
        type="button"
        className="legend__toggle"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        Legend {open ? '▾' : '▸'}
      </button>

      {open && (
        <>
          <ul className="legend__list">
            {RANKINGS.map((r) => (
              <li key={r.key}>
                <label>
                  <input
                    type="checkbox"
                    checked={visible[r.key]}
                    onChange={() => onToggle(r.key)}
                  />
                  <span className="swatch" style={{ background: r.color }} />
                  {r.label}
                  <span className="count">({counts[r.key] ?? '—'})</span>
                </label>
              </li>
            ))}
          </ul>

          <div className="placeholder-box">Summary stats (coming later)</div>
          <div className="placeholder-box">Address search (coming later)</div>
        </>
      )}
    </aside>
  )
}
