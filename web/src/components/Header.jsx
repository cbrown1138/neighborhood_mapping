import { YEARS } from '../config'

export default function Header({ year, onYearChange, onAbout, onReset }) {
  return (
    <header className="header">
      <div className="header__title">
        <h1>Neighborhood Mapping</h1>
        <p>Lower Westheimer corridor · Houston, TX</p>
      </div>
      <div className="header__actions">
        <label className="placeholder-control">
          <span>Year</span>
          <select
            value={year}
            onChange={(e) => onYearChange(Number(e.target.value))}
            disabled={YEARS.length < 2}
          >
            {YEARS.map((y) => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>
        </label>
        <button type="button" onClick={onReset}>Reset view</button>
        <button type="button" onClick={onAbout}>About</button>
      </div>
    </header>
  )
}
