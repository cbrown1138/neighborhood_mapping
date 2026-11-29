import { useState } from 'react'
import { CORRIDOR_COLOR, RANKINGS, UNRANKED_COLOR } from '../config'

const [POS, NEU, NEG] = RANKINGS
// Matches the map: a hard step at 0, then light to full color out to ±1.
const SCALE = `linear-gradient(to right, ${NEG.color}, ${NEG.light} 49.5%, ${NEU.color} 49.5% 50.5%, ${POS.light} 50.5%, ${POS.color})`

// Legend with show/hide toggles. Ranking counts show "—" until parcels load.
export default function Legend({ visible, onToggle, counts = {}, year, error }) {
  // Start collapsed on phones, where the open legend covers most of the map.
  const [open, setOpen] = useState(() => !window.matchMedia('(max-width: 600px)').matches)
  const hasRanked = RANKINGS.some((r) => counts[r.key] > 0)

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
                  <span className="count">({hasRanked ? counts[r.key] : '—'})</span>
                </label>
              </li>
            ))}
          </ul>

          <ul className="legend__list legend__list--static">
            <li>
              <span className="swatch" style={{ background: UNRANKED_COLOR }} />
              Not ranked
              <span className="count">({counts.unranked ?? '—'})</span>
            </li>
            <li>
              <span className="swatch swatch--outline" />
              City block
            </li>
            <li>
              <span className="swatch swatch--line" style={{ borderColor: CORRIDOR_COLOR }} />
              Corridor centerline
            </li>
          </ul>
          <div className="legend__scale" aria-hidden="true">
            <span style={{ background: SCALE }} />
            <div><small>−1</small><small>0</small><small>+1</small></div>
          </div>
          <p className="legend__note">
            Parcel score: floor-area-weighted mean of its businesses (+1 positive, 0 neutral, −1 negative). Without a business: homes 0, other buildings by type, parking and vacant land −1. Paved lots pull a parcel toward −1 by the share of land they cover.
          </p>
          <p className={`legend__note ${error ? 'legend__note--error' : ''}`} role={error ? 'alert' : undefined}>
            {error
              ? "Couldn't load the parcel data. Try reloading the page."
              : counts.total
                ? `${counts.total.toLocaleString()} HCAD parcels, ${year}. Counts include ${counts.stacked.toLocaleString()} condo and other stacked parcels that share an outline.`
                : 'Loading parcels…'}
          </p>
        </>
      )}
    </aside>
  )
}
