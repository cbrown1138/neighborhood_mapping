import { useState } from 'react'
import { CORRIDOR_COLOR, RANKINGS, UNRANKED_COLOR } from '../config'

// Legend with show/hide toggles. Ranking counts show "—" until parcels are ranked.
export default function Legend({ visible, onToggle, counts = {}, year }) {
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
            <span style={{ background: `linear-gradient(to right, ${RANKINGS[2].color}, ${RANKINGS[1].color}, ${RANKINGS[0].color})` }} />
            <div><small>−1</small><small>0</small><small>+1</small></div>
          </div>
          <p className="legend__note">
            Parcel score: floor-area-weighted mean of its businesses (+1 positive, 0 neutral, −1 negative). Without a business: homes 0, other buildings by type, parking and vacant land −1. Paved lots pull a parcel toward −1 by the share of land they cover.
          </p>
          <p className="legend__note">
            {counts.total ? `${counts.total.toLocaleString()} HCAD parcels, ${year}` : 'Loading parcels…'}
          </p>

          <div className="placeholder-box">Summary stats (coming later)</div>
          <div className="placeholder-box">Address search (coming later)</div>
        </>
      )}
    </aside>
  )
}
