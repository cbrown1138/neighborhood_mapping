import { YEARS } from '../config'

export default function Header({ year, onYearChange, onAbout, onReset }) {
  return (
    <header className="header">
      <div className="header__title">
        <h1>Lower Westheimer: Main Street Map</h1>
        <p>Westheimer Rd and Elgin St, Shepherd Dr to Main St · Houston, TX</p>
      </div>
      <div className="header__actions">
        {YEARS.length > 1 && (
          <label className="year-control">
            <span>Year</span>
            <select value={year} onChange={(e) => onYearChange(Number(e.target.value))}>
              {YEARS.map((y) => (
                <option key={y} value={y}>{y}</option>
              ))}
            </select>
          </label>
        )}
        <button type="button" onClick={onReset}>Reset view</button>
        <button type="button" onClick={onAbout}>About</button>
      </div>
    </header>
  )
}
