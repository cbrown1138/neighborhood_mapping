export default function Header({ onAbout, onReset }) {
  return (
    <header className="header">
      <div className="header__title">
        <h1>Neighborhood Mapping</h1>
        <p>Montrose · Houston, TX</p>
      </div>
      <div className="header__actions">
        <label className="placeholder-control">
          <span>Year</span>
          <select disabled>
            <option>—</option>
          </select>
        </label>
        <button type="button" onClick={onReset}>Reset view</button>
        <button type="button" onClick={onAbout}>About</button>
      </div>
    </header>
  )
}
